from debian

run mkdir /app
workdir /app

copy op/init_mir.sh ./op/
run op/init_mir.sh

copy frontend/src/webstatic/package.json ./frontend/src/webstatic/
copy frontend/src/assets/brew ./frontend/src/assets/brew
copy op/init_f.sh ./op/
run op/init_f.sh

copy server/requirements.txt ./server/
copy op/init_s.sh ./op/
run op/init_s.sh

copy frontend/src/ ./frontend/src/
copy op/make_f.sh ./op/
run op/make_f.sh

copy . .

cmd ./envstart.sh