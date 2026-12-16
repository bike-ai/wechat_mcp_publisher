import json
from datetime import date
import pytest
import responses
from wechat_mcp_publisher.config import Config
from wechat_mcp_publisher.core.client import WeChatClient
from wechat_mcp_publisher.tools import publication

@responses.activate
def test_official_endpoints_and_payloads():
    base = "https://api.weixin.qq.com"
    responses.post(base + "/cgi-bin/stable_token", json={"access_token": "token", "expires_in": 7200})
    responses.post(base + "/cgi-bin/freepublish/submit", json={"errcode": 0, "publish_id": "123"})
    responses.post(base + "/cgi-bin/freepublish/get", json={"errcode": 0, "publish_status": 1})
    data = {"list": [{"detail_list": [{"read_finish_rate": 0.7, "read_user_source": [{"scene_desc": "推荐"}]}]}]}
    responses.post(base + "/datacube/getarticletotaldetail", json=data)
    client = WeChatClient(Config(app_id="id", app_secret="secret"))
    assert client.submit_publication("draft")["publish_id"] == "123"
    assert client.get_publication_status("123")["publish_status"] == 1
    assert client.get_article_statistics("2026-01-01") == data
    assert json.loads(responses.calls[1].request.body) == {"media_id": "draft"}
    assert json.loads(responses.calls[2].request.body) == {"publish_id": "123"}
    assert json.loads(responses.calls[3].request.body) == {"begin_date": "2026-01-01", "end_date": "2026-01-01"}

@pytest.mark.parametrize("value", ["", "20260101", "bad", date.today().isoformat()])
def test_invalid_statistics_date_rejected(value):
    with pytest.raises(ValueError):
        publication.get_article_statistics(value)

@pytest.mark.parametrize("fn", [publication.submit_publication, publication.get_publication_status])
def test_empty_identifier_rejected(fn):
    with pytest.raises(ValueError):
        fn("  ")


@responses.activate
def test_additional_endpoints():
    base = "https://api.weixin.qq.com"
    responses.post(base + "/cgi-bin/stable_token", json={"access_token": "token", "expires_in": 7200})
    responses.get(base + "/cgi-bin/draft/count", json={"total_count": 1})
    responses.post(base + "/cgi-bin/draft/update", json={"errcode": 0})
    responses.post(base + "/cgi-bin/freepublish/batchget", json={"item": []})
    responses.post(base + "/cgi-bin/freepublish/getarticle", json={"news_item": []})
    for endpoint in ("getarticleread", "getarticleshare", "getbizsummary"):
        responses.post(base + "/datacube/" + endpoint, json={"list": []})
    client = WeChatClient(Config(app_id="id", app_secret="secret"))
    assert client.count_drafts()["total_count"] == 1
    client.update_draft("draft", 0, {"title": "标题"})
    client.list_published(0, 10)
    client.get_published("article")
    for endpoint in ("getarticleread", "getarticleshare", "getbizsummary"):
        assert client.get_statistics(endpoint, "2026-01-01", "2026-01-01") == {"list": []}
    assert json.loads(responses.calls[2].request.body) == {"media_id": "draft", "index": 0, "articles": {"title": "标题"}}
    assert json.loads(responses.calls[3].request.body) == {"offset": 0, "count": 10, "no_content": 1}
    assert json.loads(responses.calls[4].request.body) == {"article_id": "article"}


def test_summary_validation():
    with pytest.raises(ValueError):
        publication.get_content_summary("2026-01-01", "2026-02-01")
    with pytest.raises(ValueError):
        publication.get_content_summary("2026-01-02", "2026-01-01")


def test_published_pagination_validation():
    with pytest.raises(ValueError):
        publication.list_published_articles(count=21)
