FROM node:18-alpine
WORKDIR /app
COPY ./dashboard/package.json .
COPY ./dashboard/package-lock.json .
RUN npm ci --silent
COPY ./dashboard .
EXPOSE 3000
CMD ["npm", "run", "dev"]
