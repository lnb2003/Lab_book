import json
from openai import OpenAI
from app.config import settings
from app.common.exceptinos import BusinessException
from app.schemas.ai import ChatMessage, ChatRequest
from app.service import kb_service
from sqlalchemy.orm import Session
from app.service import lab_service
from app.service import equi_service
import logging

logger = logging.getLogger(__name__)

SYSTEM_PROMPT = """你是智能实验室预约系统的助手，回答要简洁。
如果下面提供了实验室资料，请依据资料回答，不要编造资料里没有的时间、规则、设备。
查询当前有哪些开放实验室、某些实验室有哪些设备时，必须调用工具，不要编造。
你不能替用户提交预约，也不能直接修改数据库。
如果用户要预约，请说明去【实验室列表】选择后提交，等待管理员审核。
"""
TOOLS = [
    {
        "type": "function",
        "function": {
            "name": "list_open_labs",
            "description": "查询当前开放中的实验室列表，可以按照名称关键字来筛选",
            "parameters": {
                "type": "object",
                "properties": {
                    "keywords": {
                        "type": "string",
                        "description": "实验室的名称关键字，可以为空",
                    }
                },
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "list_open_equipments",
            "description": "查询某个实验室下的设备列表",
            "parameters": {
                "type": "object",
                "properties": {
                    "lab_id": {
                        "type": "integer",
                        "description": "实验室ID",
                    },
                    "keywords": {
                        "type": "string",
                        "description": "实验室设备名称的关键字，可以为空",
                    },
                },
            },
        },
    },
]


def get_client():
    """创建大模型的客户端"""
    if not settings.LLM_API_KEY:
        raise BusinessException(message="未获取到大模型的API KEY")
    if not settings.LLM_BASE_URL:
        raise BusinessException(message="未获取到大模型的Base URL")
    return OpenAI(
        api_key=settings.LLM_API_KEY,
        base_url=settings.LLM_BASE_URL,
    )


def chat(db: Session, data: ChatRequest):
    if not data.messages:
        raise BusinessException(message="对话内容为空")
    # 初始化历史消息列表
    history = []
    for message in data.messages:
        if message.role in ("user", "assistant") and message.content.strip():
            # 遍历传入的data对象，将用户与AI的消息塞进历史消息列表
            # 需要将message从Pydantic数据转换成字典
            history.append(message.model_dump())

    if not history:
        raise BusinessException(message="请输入你要对话的内容")

    system_prompt = SYSTEM_PROMPT
    # 拿到最新的一条用户提问
    question = next(
        (item["content"] for item in reversed(history) if item["role"] == "user"),
        "",
    )
    if question:
        # 检索知识库
        knowledge = kb_service.search(query=question)
        if knowledge:
            system_prompt += "\n\n以下是检索到的实验室资料：\n" + knowledge
    #  获取客户端实例
    client = get_client()
    # message是封装了系统提示词的历史消息数组
    messages = [
        {"role": "system", "content": system_prompt},
        *history,
    ]

    try:
        # 一个任务可能涉及工具的多轮调用
        for _ in range(3):
            # 获取模型的返回结果（这不是文本！是一个对象！）
            result = client.chat.completions.create(
                model=settings.LLM_MODEL,
                messages=messages,
                tools=TOOLS,
                tool_choice="auto",
            )
            # choices列表中一般只有一个元素，当需要有多个候选回复的时候就会出现n个回复（n>1）
            msg = result.choices[0].message
            # tool_calls是一个列表，里面是ToolCall对象
            tool_calls = msg.tool_calls or []
            if not tool_calls:
                # 不需要调用工具
                content = msg.content
                if not content or not content.strip():
                    raise BusinessException(message="大模型没有返回内容")
                return content
            # 需要调用工具 tool_calls是列表，开始遍历
            # 把模型认为所有需要调用的工具放在一个列表中，封装成一个assistant对话塞进messages
            messages.append(
                {
                    "role": "assistant",
                    "content": msg.content or "",
                    "tool_calls": [
                        {
                            "id": call.id,
                            "type": "function",
                            "function": {
                                "name": call.function.name,
                                "arguments": call.function.arguments,
                            },
                        }
                        for call in tool_calls
                    ],
                }
            )  # toolMessage塞进message历史消息数组中（这个时候还没有开始调用工具）
            for call in tool_calls:
                # 开始遍历需要调用的工具并开始调用
                result = run_tool(db, call.function.name, call.function.arguments)
                # 这里是每个工具调用的结果包装成一个message塞进messages中
                messages.append(
                    {"role": "tool", "content": result, "tool_call_id": call.id}
                )
            raise BusinessException(message="大模型工具调用次数过多，未能生成最终回复")
    except BusinessException:
        raise
    except Exception as e:
        logger.exception("大模型调用失败")
        raise BusinessException(message="大模型调用失败，请稍后重试") from e


def run_tool(db: Session, name: str, arguments: str) -> str:
    """
    Args：数据库会话, 调用的工具名称, 传入工具的参数
    output：str
    """
    try:
        # 把json字符串转换成dict
        args = json.loads(arguments or "{}")
    except json.JSONDecodeError:
        # 返回字符串，模型看到这个错误内容后，可以自己修正参数或向用户说明
        return json.dumps({"error": "参数不是合法的json"}, ensure_ascii=False)
    try:
        """查询开放的实验室列表"""
        if name == "list_open_labs":
            keywords = (args.get("keywords") or "").strip() or None
            page = lab_service.get_lab_page_list(
                db, page=1, page_size=10, keywords=keywords, status=1
            )
            rows = [
                {
                    "id": item.id,
                    "name": item.name,
                    "location": item.location,
                    "capacity": item.capacity,
                    "open_time": item.open_time,
                    "close_time": item.close_time,
                }
                for item in page.list
            ]
            # 最后将json转换成json字符串返回
            return json.dumps({"total": page.total, "labs": rows}, ensure_ascii=False)
        """查询某个实验室中的设备列表"""
        if name == "list_open_equipments":
            lab_id = args.get("lab_id") or ""
            if not lab_id:
                return json.dumps(
                    {"error": "参数缺少实验室 lab_id"}, ensure_ascii=False
                )
            keywords = (args.get("keywords") or "").strip() or None
            page = equi_service.get_equiment_page_list(
                db, page=1, page_size=10, keywords=keywords, lab_id=int(lab_id)
            )
            rows = [
                {
                    "id": item.id,
                    "name": item.name,
                    "lab_id": item.lab_id,
                    "lab_name": item.lab_name,
                    "sepc": item.spec,
                    "quantity": item.quantity,
                    "status": item.status,
                }
                for item in page.list
            ]
            return json.dumps(
                {"total": page.total, "equipments": rows}, ensure_ascii=False
            )
        return json.dumps({"error": f"未找到工具{name}"}, ensure_ascii=False)
    except Exception as e:
        return json.dumps({"error": e.message}, ensure_ascii=False)
