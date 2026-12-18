# Toolchain for building the C lessons: gcc compiles each snippet, gdb steps through it.
# Pinned so that compiler warnings, output and stepping stay the same on every build.
FROM debian:bookworm-20241202-slim
RUN apt-get update && apt-get install -y --no-install-recommends gcc libc6-dev gdb python3 \
    && rm -rf /var/lib/apt/lists/*
WORKDIR /book
