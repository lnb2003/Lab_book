from sqlalchemy.orm import Session
from app.models.user import User
from langchain_core.tools import tool
from app.service import kb_service, lab_service, equi_service, reservation_service
from app.models.reservation import Reservation
from app.common.exceptinos import BusinessException
import json
from datetime import datetime


def build_tools(db: Session, current_user: User):
    "注册agent的所有tools的方法"

    @tool
    def search_lab_docs(query: str) -> str:
        """RAG检索相关资料"""
        try:
            return kb_service.search(query=query) or "没有检索到相关的资料"
        except Exception as e:
            # 返回值需要将json转换成json字符串
            return json.dumps({"ok": False, "error": str(e)}, ensure_ascii=False)

    @tool
    def list_open_labs(keywords: str = None) -> str:
        """查询开放的实验室列表"""
        try:
            keywords = keywords.strip() or None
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
            return json.dumps({"ok": True, "labs": rows}, ensure_ascii=False)
        except Exception as e:
            return json.dumps({"ok": True, "error": str(e)}, ensure_ascii=False)

    @tool
    def list_lab_equipments(lab_id: int, keywords: str = None) -> str:
        """查询某一个实验室中的实验设备列表"""
        try:
            keywords = keywords.strip() or None
            page = equi_service.get_equiment_page_list(
                db, page=1, page_size=10, keywords=keywords, lab_id=lab_id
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
            return json.dumps({"ok": True, "equipments": rows}, ensure_ascii=False)
        except Exception as e:
            return json.dumps({"ok": False, "error": str(e)}, ensure_ascii=False)

    @tool
    def create_lab_reservation(
        lab_id: int,
        date: str,
        start_time: str,
        end_time: str,
        equipment_id: int | None = None,
        remark: str | None = None,
    ) -> str:
        """创建预约"""
        try:
            # 组装数据
            data = Reservation(
                lab_id=lab_id,
                equipment_id=equipment_id,
                date=date,
                start_time=start_time,
                end_time=end_time,
                remark=remark,
            )
            reservation_service.create_reservation(db, current_user, data)
            return json.dumps(
                {
                    "ok": True,
                    "message": "预约已提交，请等待管理员审核",
                    "lab_id": lab_id,
                    "date": date,
                    "start_time": start_time,
                    "end_time": end_time,
                }
            )
        # 单独捕获业务错误
        except BusinessException as e:
            return json.dumps({"ok": False, "error": e.message}, ensure_ascii=False)
        except Exception as e:
            return json.dumps({"ok": False, "error": str(e)}, ensure_ascii=False)

    @tool
    def get_today() -> str:
        """获取服务器当前的日期并以规定格式返回"""
        return datetime.now().strftime("%Y-%m-%d")

    @tool
    def get_time() -> str:
        """获取服务器当前时间，返回格式为 HH:MM（24小时制）"""
        return datetime.now().strftime("%H:%M")

    return [
        search_lab_docs,
        list_open_labs,
        list_lab_equipments,
        create_lab_reservation,
        get_today,
        get_time,
    ]
