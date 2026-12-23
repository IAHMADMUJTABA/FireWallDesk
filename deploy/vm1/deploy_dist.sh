
set -e


if [ -z "$1" ];
 then
  echo "Usage: bash deploy/vm1/deploy_dist.sh <vm1-username>"
  exit 1
fi

VM_USER="$1"


cd frontend

npm install

npm run build


scp -r dist/* "$VM_USER@192.168.64.10:/var/www/app/"

echo "Done! Open http://192.168.64.10 in your browser."