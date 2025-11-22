FILE=$1
OUT=datasets/dumped.csv
TOKEN=${GITHUB_TOKEN:-}
if [ -z "$FILE" ]; then echo "Использование: $0 file_with_repo_urls"; exit 1; fi
echo "fullname,owner_type,fork,created_at,updated_at,size,stargazers_count,watchers_count,forks_count,archived,open_issues_count" > $OUT
while read -r line; do
    if [ -z "$line" ]; then continue; fi
    repo="$line"
    # normalize
    if [[ $repo == http* ]]; then
        repo=$(echo $repo | sed -E 's/.+github.com\///; s/\.git$//')
    fi
    if [ -n "$TOKEN" ]; then
        curl -s -H "Authorization: token $TOKEN" "https://api.github.com/repos/$repo" | jq -r '[.full_name, .owner.type, .fork, .created_at, .updated_at, .size, .stargazers_count, .watchers_count, .forks_count, .archived, .open_issues_count] | @csv' >> $OUT
    else
        curl -s "https://api.github.com/repos/$repo" | jq -r '[.full_name, .owner.type, .fork, .created_at, .updated_at, .size, .stargazers_count, .watchers_count, .forks_count, .archived, .open_issues_count] | @csv' >> $OUT
    fi
    sleep 1
done < $FILE