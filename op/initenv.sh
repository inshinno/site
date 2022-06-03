# packages to be manually installed in adoring_lamport:
# redis silversearcher-ag ffmpeg imagemagick libsdl2-2.0-0 libsdl2-mixer-2.0-0 libsdl2-image-2.0-0

docker network create worldend
docker run --name reverent_lamarr --network worldend --network-alias outside -p 443:443 --restart always -v ~/site/nginx-conf/:/etc/nginx/:rw -v ~/site/app:/app/:rw -v ~/site-objects:/app-objects/:rw -v /etc/localtime:/etc/localtime:ro --label sh.acme.autoload.domain=srv -d fholzer/nginx-brotli
docker run --name adoring_lamport --network worldend --network-alias inside --restart always -v ~/site/app:/app/:rw -v ~/site-objects:/app-objects/:rw -v /etc/localtime:/etc/localtime:ro -d tiangolo/uvicorn-gunicorn-fastapi

# private service: minecraft

docker run -it --name upbeat_roentgen --restart always -e EULA=TRUE -e TYPE=FORGE -p 25565:25565 -p 25565:25565/udp -e MODS="https://media.forgecdn.net/files/3813/6/OreExcavation-1.10.161.jar,https://media.forgecdn.net/files/3796/379/journeymap-1.18.2-5.8.4-forge.jar" -v ~/mcworlds:/worlds:ro -e WORLD=/worlds/basic.zip -e MOTD="Das §u§3kalte Melonenland§r von §oMr.Niuq & SeriaOfficial§r" -e OPS="strear,_Norton_I_" -e ICON=~/site-objects/database/c/pub/dump/coldmelon/basic/assets/server-icon.png -e ENABLE_QUERY=true -v /etc/timezone:/etc/timezone:ro -d itzg/minecraft-server

# -- acme.sh
# Ali keys to be manually filled with real values

docker run --name romantic_archimedes -itd --net host --restart always -v /etc/localtime:/etc/localtime:ro -v ~/site/op/dcdncert:/dcdncert -v /var/run/docker.sock:/var/run/docker.sock neilpang/acme.sh daemon
docker exec romantic_archimedes acme.sh --register-account -m strear@qq.com
docker exec -e Ali_Key="..." -e Ali_Secret="..." romantic_archimedes acme.sh --issue --dns dns_ali -d "srv.strear.cc"
docker exec -e DEPLOY_DOCKER_CONTAINER_LABEL=sh.acme.autoload.domain=srv -e DEPLOY_DOCKER_CONTAINER_KEY_FILE="/etc/nginx/certs/srv/key.pem" -e DEPLOY_DOCKER_CONTAINER_CERT_FILE="/etc/nginx/certs/srv/cert.pem" -e DEPLOY_DOCKER_CONTAINER_CA_FILE="/etc/nginx/certs/srv/ca.pem" -e DEPLOY_DOCKER_CONTAINER_FULLCHAIN_FILE="/etc/nginx/certs/srv/full.pem" -e DEPLOY_DOCKER_CONTAINER_RELOAD_CMD="service nginx force-reload" romantic_archimedes acme.sh --deploy -d "srv.strear.cc" --deploy-hook docker
docker exec -e Ali_Key="..." -e Ali_Secret="..." romantic_archimedes acme.sh --issue --dns dns_ali -d "strear.cc" -d "www.strear.cc"
docker exec -it romantic_archimedes apk add libc6-compat
docker exec -it romantic_archimedes /dcdncert/aliyun configure --profile akProfile
docker exec romantic_archimedes acme.sh --install-cert -d "strear.cc" --reloadcmd "sh /dcdncert/upload.sh"

# -- more services

# docker run --name sleepy_grothendieck -v ~/234/app:/app/:rw -v ~/234/board:/board/:rw --shm-size 2g -d botenv /app/bot/mcl

# -- /ax/... providers: .../dev.sh
