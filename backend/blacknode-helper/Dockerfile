FROM node:20-alpine
ENV NODE_ENV=production
WORKDIR /usr/src/app

# استخدام apk بدلاً من apt-get في alpine
RUN apk update && apk upgrade --no-cache

COPY ["package.json", "package-lock.json*", "npm-shrinkwrap.json*", "./"]
RUN npm install --production --silent
COPY . .
EXPOSE 3000
RUN chown -R node /usr/src/app
USER node
CMD ["npm", "start"]
