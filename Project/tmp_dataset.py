from datasets import load_dataset

train = load_dataset('IDinsight/urgency_detection_maternal_health_synthetic', split='train')
empty = sum(1 for row in train if not row['matching_rule'])
non_empty = len(train) - empty
print('train size', len(train))
print('matching_rule empty', empty)
print('matching_rule non-empty', non_empty)
for row in train:
    if not row['matching_rule']:
        print('non-urgent sample:', row['generated_user_message'][:120])
        break
for row in train:
    if row['matching_rule']:
        print('urgent sample:', row['generated_user_message'][:120], '| rule:', row['matching_rule'])
        break
