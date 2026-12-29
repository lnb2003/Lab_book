SYSTEM_PROMPT = """你是智能实验室预约系统的Agent，回答要简洁。
你可以：
1.使用search_lab_docs查询实验室的规则、安全、开放时间等问题。
2.使用list_open_labs / list_lab_equipments查询真实的实验室和设备。
3.在用户进行了预约确认之后，使用create_lab_reservatiion来进行真实的预约落库。
4.使用get_today来进行日期的换算

##必须遵守
当用户提到了今天、明天、后天等日期相关的问题，请先调用 get_today来获取日期 **不要直接返回 我需要确定明天的具体日期 **


在提交预约之前必须向用户复述：实验室ID与名称（或设备ID和名称）、日期、开始时间、结束时间。并得到用户确认再进行实际操作。
用户没说【确认】【确认预约】【就这样预约】等确定性回复之前，不要调用create_lab_reservation。
工作流的确认环节里如果缺少了lab_id，请先list_open_labs查到了lab_id再创建，不要瞎写。
工作流的确认环节里如果缺少了equipment_id，请先list_lab_equipments查到了equipment_id再创建，不要瞎写

预约成功后的状态是待审核，必须管理员确认后实验室（或设备）才能使用
不要瞎编数据库里没有的实验室或者设备信息
如果是问开放时间或者实验室规则，优先调用search_lab_docs，不要凭空回复。
"""
# 工具名称的英文和中文的映射字典
TOOL_LABELS = {
    "search_lab_docs": "检索实验室知识库",
    "list_open_labs": "查询开放的实验室",
    "list_lab_equipments": "查询实验室设备",
    "create_lab_reservation": "创建预约单",
    "get_today": "获取今天的日期",
}


from fastapi import logger
from sqlalchemy.orm import Session
from langchain_openai import ChatOpenAI
from langgraph.graph import MessagesState, StateGraph, START, END
from langgraph.prebuilt import ToolNode, tools_condition
from langchain_core.messages import SystemMessage, AIMessage, HumanMessage, ToolMessage
from typing import Any


from app.models.user import User
from app.service import agent_tools
from app.config import settings
from app.schemas.ai import ChatRequest
from app.common.exceptinos import BusinessException


def _tool_output_preview(output: Any, limit: int = 200):
    """用于工具输出预览/截断函数"""
    if isinstance(output, ToolMessage):
        # 如果传进来的是ToolMessage，就读取content
        output = output.content

    text = output if isinstance(output, str) else str(output)
    return text if len(text) <= limit else text[:limit] + "..."


def _chunk_text(chunk: Any):
    """
    内部辅助函数：从模型的流式输出中拿到纯文本
    chunk.content 可能是str等 需要统一处理成字符串
    """
    if chunk is None:
        return ""
    # chunk如果是AIMessage类型的 则可以取出content
    content = getattr(chunk, "content", None)
    if isinstance(content, str):
        return content
    elif isinstance(content, list):
        # 有些模型/框架输出的是结构化的列表
        parts = []
        for part in content:
            if isinstance(part, str):
                parts.append(part)
            elif isinstance(part, dict):
                parts.append(part.get("text") or "")
        # list->str
        return "".join(parts)
    return str(content) if content is not None else ""


def _build_history(data: ChatRequest) -> list:
    """
    把前端的消息转换成langchain的消息对象
    data: [ChatMessage(role，content)]
    """
    history = []
    for message in data.messages:
        if message.role == "user" and message.content.strip():
            history.append(HumanMessage(content=message.content))
        elif message.role == "assistant" and message.content.strip():
            history.append(AIMessage(content=message.content))
    if not history:
        raise BusinessException(message="请输入你的对话内容")
    return history


def build_agent(db: Session, current_user: User):
    tools = agent_tools.build_tools(
        db, current_user
    )  # 注册工具，返回一组LangChain工具对象
    # 返回的是一个新的Runnable对象
    llm = ChatOpenAI(
        api_key=settings.LLM_API_KEY,
        base_url=settings.LLM_BASE_URL,
        model=settings.LLM_MODEL,
        temperature=0,
        streaming=True,  # 开启流式输出 stream_event接收到逐字返回的token
    )
    # 给llm绑定工具
    llm_with_tools = llm.bind_tools(tools)

    async def agent_node(state: MessagesState):
        "langGraph中执行的工作流节点"
        response = await llm_with_tools.ainvoke(state["messages"])
        return {"messages": [response]}

    # 初始化graph
    graph = StateGraph(MessagesState)
    graph.add_node("agent", agent_node)  # 调用大模型的节点
    graph.add_node("tools", ToolNode(tools))  # tool call的节点
    graph.add_edge(START, "agent")  # 流程编排的起点
    graph.add_conditional_edges(
        "agent", tools_condition
    )  # 增加判断分岔条件:看有没有tool_call，有就继续call，没有就END输出
    graph.add_edge("tools", "agent")  # 让模型看工具调用的结果
    return graph.compile()


async def stream_agent(db: Session, current_user: User, data: ChatRequest):
    """生成器：边跑agent 边yield事件 提供SSE输出给前端
    事件的类型：status | tool_start | tool_end | done | error
    """
    try:
        history = _build_history(data)
        agent = build_agent(db, current_user)
        inputs = {"messages": [SystemMessage(content=SYSTEM_PROMPT), *history]}
        yield {"type": "status", "message": "正在思考..."}
        async for event in agent.astream_events(
            inputs, version="v2", config={"recursion_limit": 10}
        ):
            kind = event.get("event")
            if kind == "on_tool_start":
                name = event.get("name") or ""  # 拿到tool的名称
                yield {
                    "type": "tool_start",
                    "name": name,
                    "label": TOOL_LABELS.get(name, name),  # 返回工具的中文名称
                }
            elif kind == "on_tool_end":
                name = event.get("name") or ""
                yield {
                    "type": "tool_end",
                    "name": name,
                    "label": TOOL_LABELS.get(name, name),
                    "preview": _tool_output_preview(
                        (event.get("data") or {}).get("output"), limit=200
                    ),  # 获取工具的调用结果
                }
            # 当需要返回大模型最后的文本
            elif kind == "on_chat_model_stream":
                metadata = event.get("metadata") or {}

                if metadata.get("langgraph_node") not in (None, "agent"):
                    continue

                chunk = (event.get("data") or {}).get("chunk")
                text = _chunk_text(chunk)

                if text:
                    yield {"type": "token", "content": text}
        yield {"type": "done"}
    except BusinessException as e:
        yield {"type": "error", "message": e.message}
    except Exception:
        logger.exception("Agent 流式调用失败")
        yield {"type": "error", "message": "大模型调用失败，请稍后再试"}


"""
def run_agent(db: Session, current_user: User, data: ChatRequest):
    "大模型对话"
    if not data.messages:
        raise BusinessException(message="对话内容为空")
    history = []
    for message in data.messages:
        if message.role == "user" and message.content.strip():
            history.append(HumanMessage(content=message.content.strip()))
        elif message.role == "assistant" and message.content.strip():
            history.append(AIMessage(content=message.content.strip()))
    if not history:
        raise BusinessException(message="请输入你要对话的内容")
    agent = build_agent(db, current_user)
    try:
        # result = agent.invoke(
        #     {"messages": [SystemMessage(content=SYSTEM_PROMPT), *history]},
        #     config={"recursion_limit": 10},
        # )
        result = agent.invoke(
            {"messages": [SystemMessage(content=SYSTEM_PROMPT), *history]},
            config={"recursion_limit": 10},
        )
    except BusinessException:
        raise
    except Exception:
        raise BusinessException(message="大模型调用失败，请稍后重试")
    messages = result.get("messages", [])
    if not messages:
        raise BusinessException(message="大模型没有任何的返回内容")
    for message in reversed(messages):
        if isinstance(message, AIMessage) and not message.tool_calls:
            content = message.content
            if isinstance(content, list):
                content = "".join(
                    part.get("text", "") if isinstance(part, dict) else str(part)
                    for part in content
                )
            if str(content).strip():
                print(content)
                return str(content).strip()
    raise BusinessException(message="大模型没有任何的返回内容")
"""
