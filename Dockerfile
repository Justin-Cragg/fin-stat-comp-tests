# Runs the agent under test in a container that holds no answer keys and no rubric.
#
#   python -m finharness export-pack ~/finstack-pack          # on the host, once per pack change
#   docker build -t finharness .
#   docker run --rm -e ANTHROPIC_API_KEY \
#     -v ~/finstack-pack:/data:ro -v "$PWD/runs":/app/runs \
#     finharness run all --no-grade --tag plugin-0.2.0
#   python -m finharness grade runs/<run-id>                  # back on the host, where the keys are
#
# The claude-agent-sdk wheel bundles the Claude Code CLI, so no Node install is needed.
FROM python:3.13-slim

RUN useradd --create-home --uid 1000 agent
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY --chown=agent:agent . .
# Graders and their manifests are not needed in the container. Only the stripped manifests
# from export-pack (mounted at /data/manifests) are used.
RUN rm -rf /app/engagements /app/tests && mkdir -p /app/runs /work && chown agent:agent /app/runs /work

USER agent
ENV FINHARNESS_ENGAGEMENTS_ROOT=/data/packs \
    FINHARNESS_MANIFESTS_DIR=/data/manifests \
    FINHARNESS_WORK_ROOT=/work \
    PYTHONUNBUFFERED=1
ENTRYPOINT ["python", "-m", "finharness"]
CMD ["doctor"]
