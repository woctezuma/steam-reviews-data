# Steam Reviews Data — Analysis Report

Files analyzed: 1250 | total reviews: 1017757

## 1. Lexicon sentiment vs voted_up (lowest agreement, >=50 labeled English reviews)

Overall agreement on 132888 labeled sampled reviews: 0.8939

Reviews with no lexicon hits are excluded; up to 200 English reviews sampled per game.

| appid | n | labeled | agreement | voted_up |
|---|---|---|---|---|
| 410320 | 3060 | 117 | 0.624 | 0.958 |
| 379980 | 1106 | 97 | 0.629 | 0.907 |
| 678520 | 209 | 66 | 0.697 | 0.952 |
| 666020 | 526 | 98 | 0.704 | 0.926 |
| 416690 | 891 | 106 | 0.717 | 0.916 |
| 733990 | 783 | 100 | 0.720 | 0.953 |
| 523000 | 439 | 137 | 0.723 | 0.918 |
| 248860 | 2963 | 138 | 0.725 | 0.912 |
| 347620 | 4248 | 120 | 0.725 | 0.959 |
| 644560 | 6431 | 111 | 0.739 | 0.964 |

## 2. Review spikes (>3x median month, top 30 games)

Games need at least 6 active months and a median month of at least 10 reviews.

| appid | month | reviews | median |
|---|---|---|---|
| 601430 | 2017-10 | 2564 | 789 |
| 602520 | 2017-05 | 2123 | 229 |
| 236450 | 2014-09 | 1921 | 48 |
| 555220 | 2017-01 | 1811 | 221 |
| 359050 | 2015-09 | 1723 | 129 |
| 420110 | 2016-02 | 1578 | 190 |
| 602520 | 2017-11 | 1424 | 229 |
| 420110 | 2016-11 | 1386 | 190 |
| 406150 | 2017-12 | 1092 | 249 |
| 533300 | 2016-10 | 1071 | 184 |

## 3. Positive rate by language (n>=1000)

| language | n | pos_ratio |
|---|---|---|
| english | 569338 | 0.9416 |
| schinese | 168267 | 0.9473 |
| russian | 71892 | 0.9442 |
| spanish | 32186 | 0.9614 |
| german | 29354 | 0.9433 |
| brazilian | 25264 | 0.9618 |
| french | 24621 | 0.9408 |
| koreana | 24009 | 0.9282 |
| tchinese | 12729 | 0.9643 |
| japanese | 12448 | 0.9351 |
| polish | 11099 | 0.9526 |
| turkish | 8979 | 0.9359 |

## 4. Positive rate by playtime

| bin | n | pos_ratio |
|---|---|---|
| <1h | 113981 | 0.8347 |
| 1-5h | 317086 | 0.9366 |
| 5-20h | 366793 | 0.9648 |
| 20-50h | 140135 | 0.9753 |
| 50-100h | 47290 | 0.9795 |
| 100h+ | 32472 | 0.9781 |

Avg playtime (min): positive=1419, negative=646
Median playtime (min): positive=410, negative=135

## 5. Free vs paid

| category | n | pos_ratio |
|---|---|---|
| free | 20852 | 0.9509 |
| paid | 757645 | 0.9455 |
| other | 239260 | 0.9386 |

## 6. Hidden gems (score>=8, >=500 reviews, fewest owners)

| appid | name | score | total_reviews | owners |
|---|---|---|---|---|
| 589780 | The Red Strings Club | 8 (Very Positive) | 631 | 723 |
| 666140 | My Time At Portia | 8 (Very Positive) | 3308 | 2190 |
| 562500 | Warstone TD | 8 (Very Positive) | 729 | 6328 |
| 519860 | DUSK | 9 (Overwhelmingly Positive) | 1022 | 7301 |
| 571880 | Angels with Scaly Wings | 9 (Overwhelmingly Positive) | 595 | 8031 |
| 473460 | Memory Oblivion Box | 8 (Very Positive) | 535 | 8275 |
| 548430 | Deep Rock Galactic | 8 (Very Positive) | 1912 | 9248 |
| 623080 | planetarian HD | 9 (Overwhelmingly Positive) | 730 | 11438 |
| 357330 | Space Beast Terror Fright | 8 (Very Positive) | 570 | 11682 |
| 508980 | Crashday Redline Edition | 8 (Very Positive) | 563 | 11682 |
| 581270 | Old Man's Journey | 8 (Very Positive) | 522 | 12412 |
| 543260 | Wonder Boy: The Dragon's Trap | 8 (Very Positive) | 686 | 12899 |
| 666020 | Shark Dating Simulator XL | 8 (Very Positive) | 529 | 12899 |
| 559610 | Love Ribbon | 9 (Overwhelmingly Positive) | 642 | 13629 |
| 598700 | The Vagrant | 8 (Very Positive) | 654 | 15089 |
