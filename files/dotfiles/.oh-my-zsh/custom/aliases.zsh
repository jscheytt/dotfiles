alias aliases='${=EDITOR} $ZSH_CUSTOM/aliases.zsh'
alias cat='bat'
alias cos='colima start --cpu 8 --disk 250 --memory 32 --network-address --vm-type vz'
alias bym='bundle install && yarn install && rails db:migrate && rails data:migrate'
alias date-iso='date -u +"%FT%TZ"'
alias date-alphanum='date -u +"%Y%m%dT%H%M%SZ"'
alias extstat="find . -type f -name '*.*' -not -iwholename '*.svn*' -not -iwholename '*.git*' | sed 's/.*\.//' | sort | uniq -c | sort -r"
alias fp="fzf --preview 'bat --style=numbers --color=always --line-range :500 {}'"
alias functions='${=EDITOR} $ZSH_CUSTOM/functions.sh'
alias httpyac='container run --rm -it -v ${PWD}:/data ghcr.io/anweber/httpyac:latest'
alias ll='eza --icons -la'
alias mkdocs='container run --rm -it -v ${PWD}:/docs -p 8000:8000 squidfunk/mkdocs-material'
alias myip='curl -s https://api.ipify.org | xargs'
alias nd='nvim -d'
alias nv='nvim'
alias s='switch'
alias ssh-config='${=EDITOR} ~/.ssh/config'
alias ssh='/usr/bin/ssh'
alias tf='terraform'
alias tfa='terraform apply'
alias tfaa='terraform apply -auto-approve'
alias tfgraph='terraform graph -draw-cycles | dot -Tsvg > graph.svg'
alias tfp='terraform plan'
alias zshprof='time ZSH_DEBUGRC=1 zsh -i -c exit'

# Global
alias -g k='kubectl'
alias -g W='| wc -l'
alias -g C='| pbcopy'

source ${0:a:h}/functions.sh
