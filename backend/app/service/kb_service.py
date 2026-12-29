from chromadb.api.models.Collection import Collection
from chromadb.utils import embedding_functions
import chromadb
from app.config import BASE_DIR

KB_DIR = BASE_DIR / "data" / "kb"
CHROMA_DIR = BASE_DIR / "data" / "chroma"
# 向量化的模型名称
EMBEDDING_MODEL_NAME = "BAAI/bge-small-zh-v1.5"


_collection = None  # 从markdown中拿到的所有向量的集合，用来缓存向量集合

_embedding_fn = None  # 用来缓存 Embedding 函数实例


def get_embedding_fn():
    """加载文本向量化函数"""

    global _embedding_fn  # 声明修改的是全局变量
    if _embedding_fn is not None:
        # 如果已经有了向量化函数就直接返回
        return _embedding_fn
    _embedding_fn = embedding_functions.SentenceTransformerEmbeddingFunction(
        model_name=EMBEDDING_MODEL_NAME
    )  # 存入到全局变量中
    # 返回向量化函数
    return _embedding_fn


def get_collection() -> Collection:
    """懒加载并缓存 Chroma 向量数据库集合"""

    global _collection  # 声明使用模块级全局变量
    if _collection is not None:
        return _collection
    CHROMA_DIR.mkdir(parents=True, exist_ok=True)  # 确保向量知识库路径存在
    client = chromadb.PersistentClient(path=str(CHROMA_DIR))  # 创建Chroma持久化客户端
    col = client.get_or_create_collection(
        name="lab_kb", embedding_function=get_embedding_fn()
    )  # 获取名称为lab_kb的集合
    if col.count() == 0:
        # 只有集合里没有任何向量才能往里面导入知识库
        ids = []
        docs = []
        metas = []
        for path in sorted(KB_DIR.glob("*.md")):
            text = path.read_text(encoding="utf-8").strip()
            if not text:
                continue
            docs.append(text)  # 保存文档内容
            ids.append(
                path.stem
            )  # 获取文件的名称作为唯一的ID(在同一个目录里面文件的名称肯定是唯一的)
            metas.append({"source": path.name})
        if docs:
            col.add(ids=ids, documents=docs, metadatas=metas)
    _collection = col
    return _collection


def warmup():
    """启动的时候进行向量初始化（预热）"""
    col = get_collection()
    if col.count() > 0:
        # 结果是丢掉不使用
        col.query(query_texts=["预热"], n_results=1)


def search(query: str):
    """根据关键字检索向量库"""
    col = get_collection()  # 拿到已经载入知识库的向量集合
    if col.count() == 0:
        return ""
    limit = min(5, col.count())  # 限制读取的最多条数
    result = col.query(query_texts=query, n_results=limit)  # chroma执行相似度查询
    # 二维列表？里面的是同一个query的不同查询结果；外面的是不同query：因为col.search支持多个query
    # 因为方法只传入了一个query，索引取0
    docs = (result.get("documents") or [[]])[0]  # [list]
    metas = (result.get("metadatas") or [[]])[0]  # [list]
    distances = (result.get("distances") or [[]])[0]
    score_parts = []  # 存储第二次筛选之后的文档
    for doc, meta, dis in zip(docs, metas, distances):
        # score∈(0,1)，越接近1表示越相关
        score = 1 / (1 + dis)
        if score < 0.5:
            continue
        name = meta.get("source") or ""
        score_parts.append({"score": score, "content": f"{name}\n{doc}"})
    # 对使用score筛选出来的chunks按照score进行排序，再筛选一次
    # lambda 参数 : 返回值
    score_parts.sort(key=lambda x: x["score"], reverse=True)
    # 只返回最接近的2个chunk，不需要score
    final_parts = [item["content"] for item in score_parts[:2]]
    # 将列表转换成字符串返回
    return "\n\n".join(final_parts[:2])
