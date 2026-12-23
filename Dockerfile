# The runner: Python for the scripts, the Docker CLI to start the containers, and the load client.
FROM docker:29-cli AS cli

FROM python:3.13-slim-bookworm
COPY --from=cli /usr/local/bin/docker /usr/local/bin/docker
COPY loadgen /usr/local/bin/loadgen
