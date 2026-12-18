# Toolchain for building the Go lessons: go compiles each snippet, Delve steps through it.
# Pinned so that output, panics and stepping stay the same on every build.
FROM golang:1.25.14-bookworm
RUN go install github.com/go-delve/delve/cmd/dlv@v1.25.2 \
    && apt-get update && apt-get install -y --no-install-recommends python3 \
    && rm -rf /var/lib/apt/lists/*
WORKDIR /book
