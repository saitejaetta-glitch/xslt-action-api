from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
import os
from openai import OpenAI, OpenAIError

app = FastAPI()

class XSLTRequest(BaseModel):
    xsltVersion: str
    delimiter: str | None = None
    hasHeaders: bool | None = None
    transformationType: str
    sourceExample: str | None = None

class XSLTResponse(BaseModel):
    xslt: str

@app.post("/generate-xslt", response_model=XSLTResponse)
def generate_xslt(req: XSLTRequest):
    try:
        # ✅ Create OpenAI client *inside the function*
        client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))

        # Build the prompt
        prompt = f"""
Generate XSLT {req.xsltVersion} code with the following details:
- Transformation: {req.transformationType}
- Delimiter: {req.delimiter or 'None'}
- Headers present: {"Yes" if req.hasHeaders else "No"}
"""

        if req.sourceExample:
            prompt += f"\nSample input XML:\n{req.sourceExample}"

        # Make the API call
        response = client.chat.completions.create(
            model="gpt-4",
            messages=[
                {"role": "system", "content": "You are an expert in XSLT."},
                {"role": "user", "content": prompt}
            ],
            temperature=0.2
        )

        xslt_code = response.choices[0].message.content.strip()
        return XSLTResponse(xslt=xslt_code)

    except OpenAIError as e:
        raise HTTPException(status_code=500, detail=f"OpenAI error: {str(e)}")
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Server error: {str(e)}")
