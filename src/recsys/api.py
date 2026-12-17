"""FastAPI transport over the same label-free R7 recommendation ordering."""
from contextlib import asynccontextmanager
from dataclasses import asdict
import json
import logging
import os
from pathlib import Path
import time
import tomllib
from typing import Annotated, Literal

from fastapi import FastAPI, HTTPException, Path as PathParam, Query, Request
from fastapi.responses import JSONResponse
from pydantic import BaseModel, ConfigDict, Field, StringConstraints, field_validator

from recsys.serving import CUSTOMER_PATTERN, RecommendationService

CustomerID=Annotated[str,StringConstraints(strict=True,pattern=CUSTOMER_PATTERN,min_length=64,max_length=64)]
ArticleID=Annotated[str,StringConstraints(strict=True,pattern=r'^[0-9]{10}$',min_length=10,max_length=10)]
LOGGER=logging.getLogger('recsys.api')


class RecommendationResponse(BaseModel):
    customer_id:CustomerID
    model_version:str
    number_returned:int
    article_ids:list[ArticleID]
    ranking_scores:None=Field(description='No calibrated or comparable scalar scores for this classical ordering')
    fallback_used:bool
    personalized:bool
    processing_time_ms:float


class BatchRequest(BaseModel):
    model_config=ConfigDict(extra='forbid')
    customer_ids:list[CustomerID]=Field(min_length=1,max_length=100)
    k:int=Field(default=12,ge=1,le=200,strict=True)

    @field_validator('customer_ids')
    @classmethod
    def distinct(cls,values):
        if len(values)!=len(set(values)):raise ValueError('Customer IDs must be distinct')
        return values


class BatchResponse(BaseModel):
    model_version:str
    results:list[RecommendationResponse]
    processing_time_ms:float


class HealthResponse(BaseModel):
    status:Literal['ok','not_ready']
    model_ready:bool
    model_version:str|None
    artifact_role:str|None
    artifact_load_seconds:float|None


class ModelInfo(BaseModel):
    architecture:str
    artifact_role:Literal['frozen_final','historical_rebuild','synthetic_demo']
    model_version:str
    embedding_dimension:None
    candidate_budget:int
    feature_schema_version:str
    feature_schema:list[str]
    training_cutoff_exclusive:str


def artifact_path() -> Path:
    if os.getenv('HM_ARTIFACT_DIR'):return Path(os.environ['HM_ARTIFACT_DIR'])
    config=Path(os.getenv('HM_SERVING_CONFIG','configs/serving.toml'))
    return Path(tomllib.loads(config.read_text())['artifact_dir'])


class RequestLogMiddleware:
    """Log route templates after response completion, never URL IDs or bodies."""
    def __init__(self,app):self.app=app
    async def __call__(self,scope,receive,send):
        if scope['type']!='http':return await self.app(scope,receive,send)
        started=time.perf_counter();status=500
        async def capture(message):
            nonlocal status
            if message['type']=='http.response.start':status=message['status']
            await send(message)
        try:await self.app(scope,receive,capture)
        finally:
            state=scope.get('state',{});route=getattr(scope.get('route'),'path','unmatched')
            loaded=getattr(getattr(scope.get('app'),'state',None),'service',None)
            version=state.get('model_version') or (loaded.manifest['model_version'] if loaded else None)
            LOGGER.info(json.dumps({'event':'http_request','route':route,'method':scope['method'],'status':status,
                'duration_ms':(time.perf_counter()-started)*1000,'model_version':version,
                'recommendations':state.get('recommendations',0),'fallback_queries':state.get('fallback_queries',0)}))


def create_app(artifact_dir:Path|None=None) -> FastAPI:
    @asynccontextmanager
    async def lifespan(app):
        LOGGER.setLevel(logging.INFO)
        if not LOGGER.handlers:
            handler=logging.StreamHandler();handler.setFormatter(logging.Formatter('%(message)s'))
            LOGGER.addHandler(handler)
        service=RecommendationService.load(artifact_dir if artifact_dir is not None else artifact_path())
        app.state.service=service
        LOGGER.info(json.dumps({'event':'model_ready','model_version':service.manifest['model_version'],
            'role':service.manifest['artifact_role'],'load_seconds':service.startup_seconds}))
        try:yield
        finally:app.state.service=None

    app=FastAPI(title='H&M Recommendation Service',version='1.0.0',lifespan=lifespan,
        description='Frozen repeat-recency/popularity predictor selected by development evaluation. Scores are not purchase probabilities.')
    app.state.service=None
    app.add_middleware(RequestLogMiddleware)

    def service(request):
        model=request.app.state.service
        if model is None:raise HTTPException(503,'Recommendation model is not ready')
        request.state.model_version=model.manifest['model_version']
        return model

    def metrics(request,rows):
        request.state.recommendations=sum(r.number_returned for r in rows)
        request.state.fallback_queries=sum(r.fallback_used for r in rows)

    @app.exception_handler(Exception)
    async def internal_error(request:Request,exc:Exception):
        LOGGER.error(json.dumps({'event':'request_error','error_type':type(exc).__name__}))
        return JSONResponse(status_code=500,content={'detail':'Recommendation request failed'})

    @app.get('/health',response_model=HealthResponse)
    def health(request:Request):
        model=request.app.state.service
        if model is None:
            return JSONResponse(status_code=503,content={'status':'not_ready','model_ready':False,'model_version':None,'artifact_role':None,'artifact_load_seconds':None})
        return {'status':'ok','model_ready':True,'model_version':model.manifest['model_version'],
                'artifact_role':model.manifest['artifact_role'],'artifact_load_seconds':model.startup_seconds}

    @app.get('/model-info',response_model=ModelInfo)
    def info(request:Request):return service(request).model_info()

    @app.get('/recommend/{customer_id}',response_model=RecommendationResponse)
    def recommend(request:Request,customer_id:Annotated[str,PathParam(pattern=CUSTOMER_PATTERN,min_length=64,max_length=64)],
                  k:Annotated[int,Query(ge=1,le=200)]=12):
        rows=service(request).recommend([customer_id],k);metrics(request,rows)
        return asdict(rows[0])

    @app.post('/recommend/batch',response_model=BatchResponse)
    def batch(body:BatchRequest,request:Request):
        started=time.perf_counter();rows=service(request).recommend(body.customer_ids,body.k);metrics(request,rows)
        return {'model_version':rows[0].model_version,'results':[asdict(row) for row in rows],
                'processing_time_ms':(time.perf_counter()-started)*1000}

    return app

app=create_app()
