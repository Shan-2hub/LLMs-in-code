from tokens import count
from router_cache import route

def test_token_count():
    assert count([{"role":"user","content":"hello"}]) > 0

def test_router_easy():
    assert route([{"role":"user","content":"Define a list."}]).endswith("mini")
