#!/bin/bash
# parçalardan js/37b-akdev.js
cd "$(dirname "$0")"; cat 1.js 2.js 3.js 4.js 4b.js $( [ -f 5.js ] && echo 5.js ) > /tmp/claude-0/s/783266936784/scratchpad/ej/karli/dev/37b.js; echo '})(window.KK);' >> /tmp/claude-0/s/783266936784/scratchpad/ej/karli/dev/37b.js; node --check /tmp/claude-0/s/783266936784/scratchpad/ej/karli/dev/37b.js && cp /tmp/claude-0/s/783266936784/scratchpad/ej/karli/dev/37b.js /home/user/Denizproje/kizil-kanat/js/37b-akdev.js && wc -c /home/user/Denizproje/kizil-kanat/js/37b-akdev.js
