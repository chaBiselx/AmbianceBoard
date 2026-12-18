#node:26
FROM node@sha256:7cac8c49096be811e6fd4b965ace0998580f863837b09ad882cc236c461ac48a

WORKDIR /app

COPY package*.json tsconfig.json ./
COPY vite.config.ts ./

RUN npm install --ignore-scripts

COPY ./src ./src

# Compiler pour produire les assets au démarrage
CMD ["npm", "run", "watch"]