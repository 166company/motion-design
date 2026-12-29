for s in s2 s1 s3 s4; do for i in 1 2 3; do python3 shots.py $s all 648 9 >> r_$s.log 2>&1 && break; done; done; echo DONE > alldone
