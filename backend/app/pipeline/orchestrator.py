from app.pipeline.tasks import task_extract, task_rewrite, task_full


async def run_pipeline(project_id: str, mode: str):
    if mode == "extract":
        await task_extract(project_id)
    elif mode == "rewrite":
        await task_rewrite(project_id)
    elif mode == "full":
        await task_full(project_id)
    else:
        raise ValueError(f"Unknown pipeline mode: {mode}")
