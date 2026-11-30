import asyncio
import runpy

async def main():
    runpy.run_path("Wall breaker.py", run_name="__main__")
    await asyncio.sleep(0)

asyncio.run(main())
