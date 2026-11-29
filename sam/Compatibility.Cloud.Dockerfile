# Local release preparation only. Build after the candidate image; do not push
# or deploy without approval. Same application code, legacy session creation.
ARG CANDIDATE_IMAGE=drystock-persistence:candidate
FROM ${CANDIDATE_IMAGE}
ENV DRYSTOCK_SESSION_SCHEMA=1
