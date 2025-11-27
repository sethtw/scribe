# Session Scribe Frontend - Multi-Stage Dockerfile
# Vite + React + TypeScript with HMR support for development

# ==============================================================================
# Stage 1: Base - Node.js setup
# ==============================================================================
FROM node:20-alpine AS base

# Install dumb-init for proper signal handling
RUN apk add --no-cache dumb-init

# Set working directory
WORKDIR /app

# ==============================================================================
# Stage 2: Dependencies - Install npm packages
# ==============================================================================
FROM base AS dependencies

# Copy package files for layer caching
COPY package.json package-lock.json ./

# Install dependencies
RUN npm ci --prefer-offline --no-audit

# ==============================================================================
# Stage 3: Development - Vite dev server with HMR
# ==============================================================================
FROM dependencies AS development

# Copy source code
COPY . .

# Set environment variables
ENV NODE_ENV=development
ENV VITE_BACKEND_URL=ws://backend:8000

# Expose Vite dev server port
EXPOSE 5173

# Health check
HEALTHCHECK --interval=30s --timeout=10s --start-period=30s --retries=3 \
    CMD wget --quiet --tries=1 --spider http://localhost:5173/ || exit 1

# Run Vite dev server with host binding for Docker
# --host 0.0.0.0 is required for external access from host machine
ENTRYPOINT ["dumb-init", "--"]
CMD ["npm", "run", "dev", "--", "--host", "0.0.0.0"]

# ==============================================================================
# Stage 4: Builder - Production build
# ==============================================================================
FROM dependencies AS builder

# Copy source code
COPY . .

# Build production bundle
RUN npm run build

# ==============================================================================
# Stage 5: Production - Nginx serving static files
# ==============================================================================
FROM nginx:alpine AS production

# Copy custom nginx configuration
COPY nginx.conf /etc/nginx/conf.d/default.conf

# Copy built assets from builder stage
COPY --from=builder /app/dist /usr/share/nginx/html

# Expose HTTP port
EXPOSE 80

# Health check
HEALTHCHECK --interval=30s --timeout=10s --start-period=10s --retries=3 \
    CMD wget --quiet --tries=1 --spider http://localhost/ || exit 1

# Nginx runs as non-root by default in alpine image
CMD ["nginx", "-g", "daemon off;"]
