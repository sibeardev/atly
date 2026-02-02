import logging.config

from fastapi import FastAPI

from api.orders import router as orders_router
from core import config

logging.config.dictConfig(config.LOGGING_CONFIG)


app = FastAPI()
app.include_router(orders_router)
