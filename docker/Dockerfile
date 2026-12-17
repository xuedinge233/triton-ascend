ARG CANN_BASE_IMAGE=swr.cn-southwest-2.myhuaweicloud.com/base_image/ascend-ci/cann:9.2.1-a3-ubuntu22.04-py3.10
FROM ${CANN_BASE_IMAGE}

ARG TORCH_NPU_VERSION=2.13.0

ARG APTMIRROR=http://mirrors.huaweicloud.com
ARG PIP_INDEX_URL=https://repo.huaweicloud.com/repository/pypi/simple
ARG PIP_TRUSTED_HOST=repo.huaweicloud.com
ARG TORCH_INDEX_URL=https://download.pytorch.org/whl/cpu

SHELL ["/bin/bash", "-c"]
ENV DEBIAN_FRONTEND=noninteractive
ENV TZ="Asia/shanghai"

RUN sed -i "s|http://archive.ubuntu.com|${APTMIRROR}|g" /etc/apt/sources.list 2>/dev/null || true && \
    sed -i "s|http://security.ubuntu.com|${APTMIRROR}|g" /etc/apt/sources.list 2>/dev/null || true && \
    echo 'Acquire::Retries "5";' > /etc/apt/apt.conf.d/80-retries && \
    echo 'Acquire::http::Timeout "60";' >> /etc/apt/apt.conf.d/80-retries && \
    apt-get update && apt-get install -y --no-install-recommends ca-certificates curl && \
    curl -fsSL --retry 5 https://apt.llvm.org/llvm-snapshot.gpg.key -o /usr/share/keyrings/llvm.asc && \
    echo 'deb [signed-by=/usr/share/keyrings/llvm.asc] https://apt.llvm.org/jammy/ llvm-toolchain-jammy-20 main' \
        > /etc/apt/sources.list.d/llvm.list && \
    for i in 1 2 3; do \
      apt update && apt install --yes --no-install-recommends --no-install-suggests \
      bash \
      ca-certificates \
      clang-20 \
      clang-format-20 \
      cmake \
      ccache \
      curl \
      git \
      gnupg \
      lld-20 \
      make \
      ninja-build \
      sudo \
      unzip \
      vim \
      wget \
      libzstd-dev \
      zlib1g-dev \
      && break \
      || { echo "apt attempt $i failed, retrying..."; sleep 10; [ $i -eq 3 ] && exit 1; }; \
    done && \
    apt clean && rm -rf /var/lib/apt/lists/* && \
    update-alternatives --install /usr/bin/clang clang /usr/bin/clang-20 100 && \
    update-alternatives --install /usr/bin/clang++ clang++ /usr/bin/clang++-20 100 && \
    update-alternatives --install /usr/bin/clang-format clang-format /usr/bin/clang-format-20 100 && \
    update-alternatives --install /usr/bin/ld.lld ld.lld /usr/bin/ld.lld-20 100 && \
    update-alternatives --install /usr/bin/lld lld /usr/bin/lld-20 100 && \
    update-ca-certificates

# The CANN toolchain can put its own ld.lld ahead of /usr/bin.
ENV PATH="/usr/lib/llvm-20/bin:${PATH}"

# Test the default drivers used by CMake, including C++20 structured binding captures.
RUN type -a ld.lld && \
    clang --version | grep -F 'clang version 20.' && \
    clang++ --version | grep -F 'clang version 20.' && \
    clang-format --version | grep -F 'version 20.' && \
    ld.lld --version | grep -F 'LLD 20.' && \
    echo 'struct S { int x; }; int main() { auto [x] = S(0); return [x] { return x; }(); }' | \
        clang++ -std=gnu++20 -fuse-ld=lld -x c++ - -o /tmp/check-clang && \
    /tmp/check-clang && rm /tmp/check-clang

RUN mkdir -p /root/.config/pip && \
    echo -e "[global]\nindex-url = ${PIP_INDEX_URL}\ntrusted-host = ${PIP_TRUSTED_HOST}" > /root/.config/pip/pip.conf

COPY requirements.txt requirements_dev.txt ./

# A torch-npu post-release uses the same PyTorch base version.
RUN --mount=type=cache,target=/root/.cache/pip \
    python3 -m pip install --timeout 600 \
      --find-links ${TORCH_INDEX_URL}/torch/ \
      "torch==${TORCH_NPU_VERSION%%.post*}+cpu"

RUN --mount=type=cache,target=/root/.cache/pip \
    python3 -m pip install --timeout 300 -r requirements_dev.txt && \
    python3 -m pip install --timeout 300 -r requirements.txt && \
    python3 -m pip install torch-npu==${TORCH_NPU_VERSION}

RUN python3 - <<'PYTHON'
import os
import sys
from importlib.metadata import version

expected = os.environ["TORCH_NPU_VERSION"]
print(sys.version, version("torch"), version("torch-npu"))
assert version("torch-npu") == expected
assert version("torch") == expected.split(".post")[0] + "+cpu"
PYTHON

WORKDIR /home/triton
