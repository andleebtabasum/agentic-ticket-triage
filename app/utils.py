def safe_agent_call(agent_fn, ctx, fallback=None):
    try:
        return agent_fn(ctx)
    except Exception as e:
        ctx["error"] = str(e)
        if fallback:
            ctx.update(fallback)
        return ctx
