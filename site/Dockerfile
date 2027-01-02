FROM node:22-alpine
WORKDIR /site
COPY . .
RUN mkdir -p /donnees sortie && chown -R node:node /donnees /site
USER node
ENV PORT=4790 DONNEES=/donnees DERRIERE_PROXY=1
VOLUME /donnees
EXPOSE 4790
CMD ["node", "serveur.mjs"]
