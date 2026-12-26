import asyncio
import logging
import signal

from sqlalchemy.ext.asyncio import async_sessionmaker

from app.core.config import get_settings
from app.core.database import create_database_engine
from app.worker.outbox import process_outbox_batch
from app.worker.schedules import expire_unpaid_holds

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


async def run_worker() -> None:
    shutdown = asyncio.Event()
    loop = asyncio.get_running_loop()
    for stop_signal in (signal.SIGINT, signal.SIGTERM):
        try:
            loop.add_signal_handler(stop_signal, shutdown.set)
        except NotImplementedError:
            signal.signal(stop_signal, lambda *_: loop.call_soon_threadsafe(shutdown.set))

    database_url = get_settings().worker_database_url or get_settings().database_url
    engine = create_database_engine(database_url)
    sessions = async_sessionmaker(engine, expire_on_commit=False)
    logger.info("Worker started")
    try:
        while not shutdown.is_set():
            await process_outbox_batch(sessions)
            await expire_unpaid_holds(sessions)
            try:
                await asyncio.wait_for(shutdown.wait(), timeout=5)
            except TimeoutError:
                pass
    finally:
        await engine.dispose()
    logger.info("Worker stopped")


def main() -> None:
    asyncio.run(run_worker())


if __name__ == "__main__":
    main()
