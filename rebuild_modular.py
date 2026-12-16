cd /Volume1/MNPpc/BingoPinball
   sed -i 's/\r$//' rebuild_modular.py
   python3 rebuild_modular.py
   grep -n "v1.2.0" www/index.html
   ./Deploy.sh redeploy
   ./Deploy.sh push "v1.2.0: Version badge and cumulative scoring"