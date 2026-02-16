import os
import uvicorn
from dotenv import load_dotenv
from fastapi import Depends, FastAPI, HTTPException, Request, status
from fastapi.exceptions import RequestValidationError
from fastapi.middleware.cors import CORSMiddleware
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from fastapi.responses import JSONResponse
from loguru import logger

from api.v1.router import routes
load_dotenv()

origins = list(filter(None, os.getenv("ALLOWED_ORIGINS", "").split(",")))

def create_app() -> FastAPI:
    app = FastAPI(title="Integrator_API")
    
    @app.exception_handler(RequestValidationError)
    async def validation_exception_handler(request: Request, 
                                           exc:RequestValidationError):
        """Log 422 Unprocessable Entity with the variable(s) and type errors"""
        errors = exc.errors()
        for err in errors:
            loc = err.get("loc",())
            #loc is e.g. ('body', 'release_uuid') or ('body', 'selected_procedures', 0)
            field_path = ".".join(str(x) for x in loc if x != "body")
            msg = err.get("msg","")
            err_type = err.get("type", "")
            ctx = err.get("ctx",{}) or {}
            
            logger.debug(
                f"""Unprocessable Entity (422)  | path={request.url.path}
                                                | field={field_path} 
                                                | type_error={err_type}
                                                | msg={msg} 
                                                | ctx{ctx}"""
                           )
            return JSONResponse(status_code=422,
                                content={"detail", errors})
        
        
    @app.exception_handler(HTTPException)
    async def http_exception_handler(request: Request, exc:HTTPException):
        """LOG HTTP exceptions when in debug mode"""
        if exc.status_code == status.HTTP_400_BAD_REQUEST:
            logger.debug(
                f"""Bad Request (400)   | path={request.url.path} 
                                        | detail={exc.detail}"""
            )
    
    app.add_middleware(
        CORSMiddleware,
        allow_origins=origins,
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
        )
    
    app.include_router(routes.router, prefix="/v1")
    
    @app.get("/")
    async def read_root():
        return{"message": "Speak friend and enter"}
    
    return app

app = create_app()

if __name__ == "__main__":
    uvicorn.run("app:app", host="0.0.0.0", port=8080, log_level="debug")