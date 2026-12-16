"""Exercise a real AI game. This starts and completes a new saved match."""

import argparse
import json
import time
from urllib.error import HTTPError
from urllib.request import Request, urlopen


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--url", default="https://swb-rl.jkdv1.net")
    args = parser.parse_args()

    def request(path, body=None):
        data = None if body is None else json.dumps(body).encode()
        req = Request(args.url.rstrip("/") + path, data=data,
                      headers={"Content-Type": "application/json"})
        with urlopen(req, timeout=180) as response:
            return json.load(response)

    assert request("/api/health") == {"ok": True}
    start = time.monotonic()
    state = request("/api/new-match", {"seed": 7, "human_player": 0})
    assert len(state["available_models"]) == 6
    assert len(state["available_decks"]) == 8
    assert state["warnings"] == []
    assert state["players"][state["ai_player"]]["hand"] is None
    image = next(card["image_url"] for card in state["players"][0]["hand"] if card["image_url"])
    with urlopen(args.url.rstrip("/") + image, timeout=30) as response:
        assert response.headers.get_content_type() == "image/png"
        assert response.read(8) == b"\x89PNG\r\n\x1a\n"
    try:
        request("/api/action", {"action": -1})
    except HTTPError as error:
        assert error.code == 400
    else:
        raise AssertionError("illegal action was accepted")

    # Pass whenever possible, otherwise resolve a mandatory choice. This is a
    # transport/inference smoke test, not a test of human policy strength.
    actions = 0
    while not state["terminated"] and not state["truncated"]:
        assert state["human_turn"] and state["actions"]
        action = next((a for a in state["actions"] if a["kind"] == "end_turn"), state["actions"][0])
        state = request("/api/action", {"action": action["id"]})
        actions += 1
        if actions > 300:
            raise AssertionError("game did not finish within 300 human actions")
    assert state["terminated"] and not state["truncated"]
    record = request("/api/history/" + state["match_id"])
    assert record["status"] == "completed"
    assert any(a["actor_role"] == "ai" for a in record["actions"])
    assert any(a["actor_role"] == "human" for a in record["actions"])
    assert any(m["match_id"] == state["match_id"] for m in request("/api/history")["matches"])
    print(json.dumps({
        "match_id": state["match_id"], "status": record["status"],
        "winner": state["winner"], "turn": state["turn"],
        "human_actions": actions, "recorded_actions": len(record["actions"]),
        "seconds": round(time.monotonic() - start, 3),
        "images": "PNG verified", "illegal_action": "400 verified",
    }, indent=2))


if __name__ == "__main__":
    main()
