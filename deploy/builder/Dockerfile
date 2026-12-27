# Image of the generation service: Cocos CLI + middle engine + the generation pipeline (gen/).
# Build context = the root of the game repo:
#   docker build --platform linux/amd64 -f deploy/builder/Dockerfile -t sparenets-game-builder .
# What is sent to Docker is limited by Dockerfile.dockerignore next to this file.

FROM node:22-bookworm-slim AS node

FROM ubuntu:24.04 AS base
RUN apt-get update \
 && apt-get install -y --no-install-recommends ca-certificates xauth xvfb libgl1 libgl1-mesa-dri libglx-mesa0 libegl1 python3-pil \
 && rm -rf /var/lib/apt/lists/*
COPY --from=node /usr/local/bin/node /usr/local/bin/node
COPY --from=node /usr/local/lib/node_modules /usr/local/lib/node_modules
RUN ln -s ../lib/node_modules/npm/bin/npm-cli.js /usr/local/bin/npm \
 && ln -s ../lib/node_modules/npm/bin/npx-cli.js /usr/local/bin/npx

# The Cocos CLI, compiled from source. Slow, but cached until setup-cocos.mjs changes.
FROM base AS cocos
RUN apt-get update && apt-get install -y --no-install-recommends git python3 make g++ && rm -rf /var/lib/apt/lists/*
WORKDIR /app
COPY tools/setup-cocos.mjs tools/
RUN node tools/setup-cocos.mjs \
 && find .tools -name .git -prune -exec rm -rf {} + \
 && rm -rf /root/.npm
# Cocos remembers file times to the millisecond, image layers keep whole seconds only. Without
# this the caches made below look out of date and every build compiles the engine again.
RUN find .tools -exec touch --no-dereference --date=2026-01-01T00:00:00Z {} +

FROM base AS builder
RUN useradd --create-home builder && mkdir /app && chown builder /app
USER builder
WORKDIR /app
COPY --from=cocos --chown=builder /app/.tools .tools
# The type checker and the model provider's SDK.
COPY --chown=builder package.json package-lock.json ./
RUN npm ci && rm -rf ~/.npm
COPY --chown=builder tools/build.mjs tools/engine-state.mjs tools/engine-version.mjs tools/fonts.mjs tools/shrink.mjs tools/manual.mjs tools/content.mjs tools/split.mjs tools/engineloader.js tools/
COPY --chown=builder engine engine
COPY --chown=builder examples examples
# What the engine file is made of that the platform hands out (release.mjs puts the list there). Games leave here without
# their engine, and every build compares the engine it took out with this list: an image with another engine, or one
# that compiles it to something else than the owner's computer did, fails right here.
COPY --chown=builder deploy/builder/.engine engines
RUN node --input-type=module -e "import { existsSync } from 'node:fs'; import { engineState } from '/app/tools/engine-state.mjs'; const { hash } = engineState(); if (!existsSync('/app/engines/' + hash + '.json')) { console.error('this is engine ' + hash + ', and its list is not in deploy/builder/.engine: run node release.mjs --builder --prepare'); process.exit(1); }"
# Build one example now and keep its project: every real build starts from this copy,
# which saves the one-time compile of the engine scripts.
RUN node tools/build.mjs examples/jump.ts --work /app/work --out /tmp/first --split --engine-gate --engine-dir /app/engines \
 || { cat /app/work/*.log; exit 1; }
RUN rm -rf /tmp/first work/project/build work/project/assets/game work/project/assets/resources work/*.log && mv work warm
# Last, because these change most often.
COPY --chown=builder server server
COPY --chown=builder prompts prompts
COPY --chown=builder gen gen
EXPOSE 8080
CMD ["node", "gen/hosted.ts"]
