from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse



class LlmFailure(Exception):
    def __init__(self,name:str):
        self.name=name

class LlmTimeout(Exception):
    def __init__(self,name:str):
        self.name=name

