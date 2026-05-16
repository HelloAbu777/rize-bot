import pytest

from src.tools.registry import ToolRegistry


@pytest.mark.asyncio
async def test_register_and_execute():
    reg = ToolRegistry()

    async def echo(message: str) -> dict:
        return {"echoed": message}

    reg.register(
        name="echo",
        description="Echo input",
        parameters={"message": {"type": "string"}},
        required=["message"],
        fn=echo,
    )

    assert "echo" in reg.names()
    result = await reg.execute("echo", {"message": "hi"})
    assert result == {"echoed": "hi"}


def test_to_gemini_declarations():
    reg = ToolRegistry()

    async def f():
        return {}

    reg.register(
        name="f",
        description="d",
        parameters={"x": {"type": "string"}},
        required=["x"],
        fn=f,
    )
    decls = reg.to_gemini_declarations()
    assert len(decls) == 1
    assert decls[0]["name"] == "f"
    assert decls[0]["parameters"]["type"] == "object"
    assert "x" in decls[0]["parameters"]["properties"]
    assert decls[0]["parameters"]["required"] == ["x"]


def test_register_duplicate_raises():
    reg = ToolRegistry()

    async def f():
        return {}

    reg.register("f", "d", {}, f)
    with pytest.raises(ValueError):
        reg.register("f", "d", {}, f)


@pytest.mark.asyncio
async def test_execute_unknown_tool_raises():
    reg = ToolRegistry()
    with pytest.raises(KeyError):
        await reg.execute("missing", {})
