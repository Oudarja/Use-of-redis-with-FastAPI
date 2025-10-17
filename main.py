'''
What is asynccontextmanager?
asynccontextmanager is a decorator from the Python module contextlib.
It allows you to create a context manager (a block that does setup and cleanup) using 
an async function — i.e., one that can await asynchronous tasks.
'''
from contextlib import asynccontextmanager
from fastapi import FastAPI
import httpx
import json
from redis import Redis



@asynccontextmanager
async def lifespan(app: FastAPI):
    # Setup: Create and store a Redis client in the app state
    redis_client = Redis(host='localhost', port=6379, db=0)
    app.state.redis = redis_client
    # Setup: Create and store an HTTP client in the app state
    app.state.http_client = httpx.AsyncClient()
    yield
    # Teardown: Close the Redis client connection
    redis_client.close()
    # Teardown: Close the HTTP client connection
    await app.state.http_client.aclose()



# Create FastAPI app with the defined lifespan
app = FastAPI(lifespan=lifespan)

# https://dummyjson.com/products

@app.get("/entries")
async def read_items():

    val=app.state.redis.get("products")

    if val is None:
        # Use the HTTP client from the app state to fetch data
        response=await app.state.http_client.get("https://dummyjson.com/products")
        # Parse and return the JSON data from the response
        # initially response is in string-like JSON (like '{"products":[...]}').
        # after using .json() method it will convert into dictionary format
        # ***The .json() method only exists on HTTP response objects, so we can use it here
        data=response.json()
        # Store the fetched data in Redis cache
        # json.dumps() will convert dictionary into string format
        app.state.redis.set("products", json.dumps(data))
        return data
    else:
        # If data is found in Redis, parse it from string back to dictionary
        data=json.loads(val)
        return data

    












