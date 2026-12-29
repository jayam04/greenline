# Base dependencies stage
FROM node:20-slim AS deps
WORKDIR /app
COPY package*.json ./
RUN npm ci

# Development stage (runs npm run dev with fast hot-reloading)
FROM node:20-slim AS dev
WORKDIR /app
ARG NEXT_PUBLIC_LOG_LEVEL=warning
ENV NEXT_PUBLIC_LOG_LEVEL=$NEXT_PUBLIC_LOG_LEVEL
COPY package*.json ./
RUN npm ci
COPY . .
ENV NODE_ENV=development
EXPOSE 3000
CMD ["npm", "run", "dev", "--", "-H", "0.0.0.0", "-p", "3000"]

# Production builder stage (runs next build)
FROM deps AS builder
ARG NEXT_PUBLIC_AUTH0_DOMAIN
ARG NEXT_PUBLIC_AUTH0_CLIENT_ID
ARG NEXT_PUBLIC_AUTH0_AUDIENCE
ARG NEXT_PUBLIC_AUTH0_ENABLED=false
ARG NEXT_PUBLIC_LOG_LEVEL=warning
ARG NETWORTH_URL=http://networth:8000
ARG COMMUNITY_URL=http://community:8002/api/v1/community
ENV NEXT_PUBLIC_AUTH0_DOMAIN=$NEXT_PUBLIC_AUTH0_DOMAIN
ENV NEXT_PUBLIC_AUTH0_CLIENT_ID=$NEXT_PUBLIC_AUTH0_CLIENT_ID
ENV NEXT_PUBLIC_AUTH0_AUDIENCE=$NEXT_PUBLIC_AUTH0_AUDIENCE
ENV NEXT_PUBLIC_AUTH0_ENABLED=$NEXT_PUBLIC_AUTH0_ENABLED
ENV NEXT_PUBLIC_LOG_LEVEL=$NEXT_PUBLIC_LOG_LEVEL
ENV NETWORTH_URL=$NETWORTH_URL
ENV COMMUNITY_URL=$COMMUNITY_URL
COPY . .
RUN npm run build

# Production runner stage (minimal, runs next start)
FROM node:20-slim AS runner
WORKDIR /app
ENV NODE_ENV=production
COPY --from=builder /app/package*.json ./
COPY --from=builder /app/.next ./.next
COPY --from=builder /app/public ./public
COPY --from=builder /app/node_modules ./node_modules
EXPOSE 3000
CMD ["npm", "start"]
