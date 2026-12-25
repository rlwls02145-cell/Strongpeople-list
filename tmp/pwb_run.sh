# 화면 검사를 폭 2 x 묶음 3 으로 나눠 동시에 돌린다. bash tmp/pwb_run.sh <주소>
export PYTHONIOENCODING=utf-8
rm -f tmp/pwb_chk_*.log
for w in 1440 390; do
  timeout 110 python tmp/pwb_chk.py $1 $w final hotdeal agency type4 in-2 in-4 > tmp/pwb_chk_${w}_a.log 2>&1 &
  timeout 110 python tmp/pwb_chk.py $1 $w inbound-final inbound-hotdeal inbound-agency > tmp/pwb_chk_${w}_b.log 2>&1 &
  timeout 110 python tmp/pwb_chk.py $1 $w insta inbound-insta > tmp/pwb_chk_${w}_c.log 2>&1 &
done
wait
grep -h -v '^OK' tmp/pwb_chk_*.log; echo "통과 $(cat tmp/pwb_chk_*.log | grep -c '^OK')"
