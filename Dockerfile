# The spine as one container: the page, the agent and your documents.
#
#   docker build -t my-product .
#   docker run --rm -p 7870:7870 -v "$PWD/data:/data" \
#     -e OPENAI_API_KEY=<your key> \
#     -e OPENAI_BASE_URL=https://learn.modernaipro.com/api/llm/v1 \
#     -e PRODUCT_SECRET=<a long random string> \
#     my-product
#
# Open http://127.0.0.1:7870/?k=<PRODUCT_SECRET>. No secret, no page: the
# container refuses to listen on 0.0.0.0 without one. Keys come from the
# environment at run time. Nothing secret is baked into the image, and
# .dockerignore keeps .env out. Traces and the outbox go to /data, so mount it:
# they are your evidence, and a container's own disk is gone when it stops.
FROM python:3.12-slim
WORKDIR /app
COPY requirements.txt ./
RUN pip install --no-cache-dir -r requirements.txt
COPY labs/ labs/
COPY product/ product/
ENV MAI_TRACE_FILE=/data/traces.jsonl PRODUCT_OUTBOX=/data/outbox PYTHONUNBUFFERED=1
EXPOSE 7870
CMD ["python", "labs/lab_1_spine.py", "--web", "--host", "0.0.0.0", "--port", "7870"]
