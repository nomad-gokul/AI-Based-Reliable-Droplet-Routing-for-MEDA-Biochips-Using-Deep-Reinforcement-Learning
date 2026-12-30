# Experiment 265: ties by time help only while the chip is fault-free

## One run planned on a fresh chip (chip 0)

| track | plan | run time | mean transport over least time | limit |
|---|---|---|---|---|
| A-pcr-real-mh | least time | 1181 | 1.000 | 1772 |
| A-pcr-real-mh | min expected cycles | 1863 | 1.644 | 1772 |
| A-pcr-real-mh | min expected cycles, ties by time | 1387 | 1.161 | 1772 |
| A-invitro-real-mh | least time | 5382 | 1.000 | 8073 |
| A-invitro-real-mh | min expected cycles | 8644 | 1.610 | 8073 |
| A-invitro-real-mh | min expected cycles, ties by time | 6388 | 1.164 | 8073 |

## Mean run time as the chip wears (20 chips)

| track | router | run 1 | run 2 | run 4 | run 8 | limit |
|---|---|---|---|---|---|---|
| A-pcr-real-mh | ours | 1186 | 1200 | 1258 | 1376 | 1772 |
| A-pcr-real-mh | min expected cycles | 1836 | 1823 | 1882 | 2119 | 1772 |
| A-pcr-real-mh | ties by time | 1402 | 1549 | 1792 | 2089 | 1772 |
| A-invitro-real-mh | ours | 5560 | 6208 | 7242 | 8372 | 8073 |
| A-invitro-real-mh | min expected cycles | 8311 | 9300 | 10985 | 12305 | 8073 |
| A-invitro-real-mh | ties by time | 7427 | 9197 | 10888 | 12218 | 8073 |
| A-pcr-30x60-ds | ours | 1186 | 1204 | 1242 | 1310 | 1772 |
| A-pcr-30x60-ds | min expected cycles | 1626 | 1473 | 1532 | 1719 | 1772 |
| A-pcr-30x60-ds | ties by time | 1484 | 1443 | 1518 | 1731 | 1772 |
| A-invitro-30x60-ds | ours | 5546 | 5906 | 6718 | 9086 | 8073 |
| A-invitro-30x60-ds | min expected cycles | 6998 | 7793 | 9410 | 12626 | 8073 |
| A-invitro-30x60-ds | ties by time | 6873 | 7791 | 9366 | 12614 | 8073 |
