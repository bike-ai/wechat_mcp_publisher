"""公众号发表任务及官方内容数据统计。"""
from datetime import date
from typing import Any
from ..core.client import get_client


def submit_publication(media_id: str) -> dict[str, Any]:
    """将指定草稿提交发表（不等于向粉丝群发）。返回任务 ID，需查询状态确认结果。"""
    media_id = (media_id or "").strip()
    if not media_id:
        raise ValueError("media_id 不能为空")
    return get_client().submit_publication(media_id)


def get_publication_status(publish_id: str) -> dict[str, Any]:
    """查询发表任务状态；只有微信返回成功状态才表示发表成功。"""
    publish_id = (publish_id or "").strip()
    if not publish_id:
        raise ValueError("publish_id 不能为空")
    return get_client().get_publication_status(publish_id)


def get_article_statistics(publish_date: str) -> dict[str, Any]:
    """按发表日期查询文章详细统计；一次一天，数据截至昨日，原样返回微信字段。"""
    try:
        parsed = date.fromisoformat(publish_date)
        if parsed.isoformat() != publish_date:
            raise ValueError
    except (TypeError, ValueError):
        raise ValueError("publish_date 必须为 YYYY-MM-DD") from None
    if parsed >= date.today():
        raise ValueError("只能查询昨日或更早的发表日期")
    return get_client().get_article_statistics(publish_date)
