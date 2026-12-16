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


def list_published_articles(offset: int = 0, count: int = 20) -> dict[str, Any]:
    """分页查询已发表文章；不包含正文，count 范围 1 至 20。"""
    if offset < 0 or not 1 <= count <= 20:
        raise ValueError("offset 须非负，count 须为 1 至 20")
    return get_client().list_published(offset, count)


def get_published_article(article_id: str) -> dict[str, Any]:
    """按 article_id 查询已发表文章详情。"""
    article_id = (article_id or "").strip()
    if not article_id:
        raise ValueError("article_id 不能为空")
    return get_client().get_published(article_id)


def _parse_date(value: str) -> date:
    try:
        parsed = date.fromisoformat(value)
        if parsed.isoformat() != value:
            raise ValueError
    except (TypeError, ValueError):
        raise ValueError("日期须为 YYYY-MM-DD") from None
    if parsed >= date.today():
        raise ValueError("只能查询昨日或更早日期")
    return parsed


def get_daily_read_statistics(stat_date: str) -> dict[str, Any]:
    """查询指定一天的已发表文章阅读统计，返回微信原始字段。"""
    _parse_date(stat_date)
    return get_client().get_statistics("getarticleread", stat_date, stat_date)


def get_daily_share_statistics(stat_date: str) -> dict[str, Any]:
    """查询指定一天的已发表文章分享统计，返回微信原始字段。"""
    _parse_date(stat_date)
    return get_client().get_statistics("getarticleshare", stat_date, stat_date)


def get_content_summary(begin_date: str, end_date: str) -> dict[str, Any]:
    """查询发表内容汇总，日期区间包含起止日，最长 30 天，结束日期不晚于昨日。"""
    start, end = _parse_date(begin_date), _parse_date(end_date)
    if start > end or (end - start).days >= 30:
        raise ValueError("日期区间须按顺序且不超过 30 天")
    return get_client().get_statistics("getbizsummary", begin_date, end_date)
