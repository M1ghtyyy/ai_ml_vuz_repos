#!/bin/bash

declare -gr APP_NAME="dump"
declare -gr APP_VERSION="0.0.1"
declare -gr VERBOSE=3
declare -gr csv_file="dataset.csv"

###############################################
### Print functions
###############################################
###############################

## Check type of variable.
# Arguments:
#   $1 - Variable
# Outputs:
#   Writes type to STDOUT
##############################
function vartype() {
  local var
  local reg
  var=$(declare -p "$1" 2>/dev/null)
  reg='^declare -n [^=]+=\"([^\"]+)\"$'
  while [[ $var =~ $reg ]]; do
    var=$(declare -p "${BASH_REMATCH[1]}")
  done
  case "${var#declare -}" in
  a*) echo "ARRAY" ;;
  A*) echo "HASH" ;;
  i*) echo "INT" ;;
  x*) echo "EXPORT" ;;
  *) echo "OTHER" ;;
  esac
}

###############################
# Write string or value of variable to logger stream, if VERBOSE > 2
# Globals:
#   VERBOSE
# Arguments:
#   $1 - string or variable
# Outputs:
#   Writes string to >&3
##############################
function log::debug() {
  local deb_str
  if ((VERBOSE > 2)); then
    local var_type
    var_type=$(vartype "$1")
    case $var_type in
    HASH)
      declare -n arr=$1
      deb_str="Values are: "
      for i in "${!arr[@]}"; do
        deb_str+="[$i]=${arr[$i]} "
      done
      ;;
    ARRAY)
      declare -n arr=$1
      deb_str="Values are: "
      for i in "${arr[@]}"; do
        deb_str+="$i "
      done
      ;;
    *) deb_str="$1" ;;
    esac
    echo -e "${Blue}[DEBG] $deb_str${ncolor}" >&3
    # printf "${Blue}[DEBG] $deb_str${ncolor}\n" >&3
  fi
}

###############################
# Write string to logger stream, if VERBOSE > 1
# Globals:
#   VERBOSE
# Arguments:
#   $1 - Comment string
#   STDIN
# Outputs:
#   Writes string to >&3
##############################
function log::info() {
  local str
  if ((VERBOSE > 1)); then
    if [ ! -t 0 ]; then
      while read -r str; do
        echo -e "[INFO] $str" >&3
      done
    else
      echo -e "[INFO] $*" >&3
    fi
  fi
}

###############################
# Write warning message to logger stream
# Globals:
#   VERBOSE
# Arguments:
#   $1 - string to echo
# Outputs:
#   Writes string to >&3
##############################
function log::err() {
  echo -e "${Red}[ERRO] ${1:-Error}${ncolor}" >&3
}

function init_csv() {
  local -a csv_array
  csv_array+=("fullname","owner_type","fork","created_at","updated_at","size","stargazers_count","watchers_count","forks_count","archived","open_issues_count")
  for csv_line in "${csv_array[@]}"; do
    echo "$csv_line" > "$csv_file"
  done
}

function get_repo_info() {
  local curl_status
  local response
  local HTTP_BODY
  local HTTP_STATUS

  
  # Dataset fields
  local fullname="$(echo $1 |sed 's/github.com\///g')"
  local owner_type
  local fork
  local created_at
  local updated_at 
  local size
  local stargazers_count
  local watchers_count
  local forks_count
  local archived
  local open_issues_count
  local -a csv_array
  # TODO: получить частоту коммитов
  
  response=$(curl --silent --write-out "HTTPSTATUS:%{http_code}"\
  --url "https://api.github.com/repos/$fullname"\
  --header 'Accept: application/json'\
  -L) ; curl_status=$?  ## -k -> nossl

#   log::info "Curl status is: ${curl_status}" ### WTF?!

  if [[ "${curl_status}" = 0 ]]
  then
    HTTP_BODY=$(echo ${response} | sed -E 's/HTTPSTATUS\:[0-9]{3}$//')
    HTTP_STATUS=$(echo ${response} | tr -d '\n' | sed -E 's/.*HTTPSTATUS:([0-9]{3})$/\1/')
    log::debug "HTTP_BODY is: ${HTTP_BODY}"
    log::debug "HTTP_STATUS is: ${HTTP_STATUS}"
    if [[ "${HTTP_STATUS}" = 200 ]] ; then
      owner_type=$(echo ${HTTP_BODY} |jq -r .owner.type)
      fork=$(echo ${HTTP_BODY} |jq -r .fork)
      created_at=$(echo ${HTTP_BODY} |jq -r .created_at)
      updated_at=$(echo ${HTTP_BODY} |jq -r .updated_at)
      size=$(echo ${HTTP_BODY} |jq -r .size)
      stargazers_count=$(echo ${HTTP_BODY} |jq -r .stargazers_count)
      watchers_count=$(echo ${HTTP_BODY} |jq -r .watchers_count)
      forks_count=$(echo ${HTTP_BODY} |jq -r .forks_count)
      archived=$(echo ${HTTP_BODY} |jq -r .archived)
      open_issues_count=$(echo ${HTTP_BODY} |jq -r .open_issues_count)
      csv_array+=("$fullname","$owner_type","$fork","$created_at","$updated_at","$size","$stargazers_count","$watchers_count","$forks_count","$archived","$open_issues_count")
      log::debug "${description}"
    else
        log::err "Bad HTTP status for - $HTTP_STATUS $HTTP_BODY"
      fi
  else
        log::err "Bad connection status" 
  fi
  
  for csv_line in "${csv_array[@]}"; do
    echo "$csv_line" >> "$csv_file"
  done
}

function main() {
  if [ $# -eq 0 ]; then
    echo "Использование: $0 <имя_файла>"
    exit 1
  fi
  
  file="$1"

  if [ ! -f "$file" ]; then
    echo "Ошибка: файл '$file' не найден."
    exit 1
  fi
  
  init_csv

  while IFS= read -r line; do
    get_repo_info "$line"  # 60 requests per hour.
    echo "$line"
    echo ""
    sleep 1
  done < "$file"

}

exec 3>&1 #1>"$LOG_FILE" 2>&1
main "$@"
