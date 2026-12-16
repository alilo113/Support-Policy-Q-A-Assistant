import json
import logging

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from starlette.responses import StreamingResponse

from retrieval import (
    answer_fintech_support_question_with_sources,
    stream_fintech_support_question_with_sources,
)

app = FastAPI()
logger = logging.getLogger(__name__)

class promptSchema(BaseModel):
    prompt: str

@app.post("/question")
def question_handler(payload: promptSchema):
    try:
        response, sources = answer_fintech_support_question_with_sources(
            question=payload.prompt,
        )
        return {"response": response, "sources": sources}
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/question/stream")
def question_stream_handler(payload: promptSchema) -> StreamingResponse:
    def event_stream():
        try:
            for event in stream_fintech_support_question_with_sources(
                question=payload.prompt,
            ):
                frame = f"data: {json.dumps(event, ensure_ascii=False)}\n\n"
                yield frame.encode("utf-8")
        except ValueError as error:
            frame = f"data: {json.dumps({'type': 'error', 'detail': str(error)}, ensure_ascii=False)}\n\n"
            yield frame.encode("utf-8")
        except Exception:
            logger.exception("Unexpected error while streaming a support answer.")
            frame = f"data: {json.dumps({'type': 'error', 'detail': 'The support service could not complete the answer.'})}\n\n"
            yield frame.encode("utf-8")

    return StreamingResponse(
        event_stream(),
        media_type="text/event-stream",
        headers={
            "Cache-Control": "no-cache",
            "X-Accel-Buffering": "no",
        },
    )