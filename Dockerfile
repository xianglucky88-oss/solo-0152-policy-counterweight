ARG BASE_IMAGE=python:3.11.2-slim-bullseye
FROM ${BASE_IMAGE}
WORKDIR /opt/policy-counterweight
COPY policycounterweight/ policycounterweight/
COPY examples/ examples/
RUN python -c 'import sys; assert sys.version_info[:3] == (3, 11, 2)' && python -m compileall -q policycounterweight examples
CMD ["python", "-B", "-m", "examples"]
