import math
from pathlib import Path
from typing import Literal

from fastapi import FastAPI, HTTPException
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field


class CalculationRequest(BaseModel):
    a: float = Field(allow_inf_nan=False)
    b: float = Field(allow_inf_nan=False)
    operation: Literal["add", "subtract", "multiply", "divide"]


app = FastAPI(title="Calculator")


@app.post("/calc")
def calculate(request: CalculationRequest) -> dict[str, float]:
    if request.operation == "add":
        result = request.a + request.b
    elif request.operation == "subtract":
        result = request.a - request.b
    elif request.operation == "multiply":
        result = request.a * request.b
    else:
        if request.b == 0:
            raise HTTPException(status_code=422, detail="Cannot divide by zero.")
        result = request.a / request.b

    if not math.isfinite(result):
        raise HTTPException(status_code=422, detail="Result is outside the supported numeric range.")

    return {"result": result}


static_dir = Path(__file__).parent / "static"
app.mount("/", StaticFiles(directory=static_dir, html=True), name="static")
