from pydantic import BaseModel,Field

class RequestModel(BaseModel):
    prompt: str =Field(max_length=100)
    model_name: str|None=None


class ResponseModel(BaseModel):
    answer: str =Field(max_length=1000)
    llm_model:str
    latency: float=Field(gt=0)

