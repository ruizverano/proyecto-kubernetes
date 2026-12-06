FROM node:20-bookworm-slim

ENV NODE_ENV=production
WORKDIR /usr/src/app

COPY package*.json ./
RUN npm ci --omit=dev && npm cache clean --force

COPY server.js ./

# Usuario sin privilegios incluido en la imagen oficial de Node (uid 1000)
USER node

EXPOSE 5000

CMD ["node", "server.js"]
