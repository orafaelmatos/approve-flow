FROM node:20-alpine AS deps

WORKDIR /workspace

COPY package.json ./package.json
COPY package-lock.json ./package-lock.json
COPY apps/web/package.json ./apps/web/package.json
COPY packages/shared/package.json ./packages/shared/package.json

RUN npm ci

COPY apps/web ./apps/web
COPY packages/shared ./packages/shared

RUN npm --workspace @procureflow/web run build

FROM node:20-alpine AS runner

ENV NODE_ENV=production \
    HOSTNAME=0.0.0.0 \
    PORT=3000

WORKDIR /app

COPY --from=deps /workspace/apps/web/.next/standalone ./
COPY --from=deps /workspace/apps/web/.next/static ./apps/web/.next/static
COPY --from=deps /workspace/apps/web/public ./apps/web/public

EXPOSE 3000

CMD ["node", "apps/web/server.js"]
