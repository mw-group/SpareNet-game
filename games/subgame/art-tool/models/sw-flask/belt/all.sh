cd ${0:A:h}; for n in "$@"; do cp job-$n.json job.json; zsh go.sh; done
