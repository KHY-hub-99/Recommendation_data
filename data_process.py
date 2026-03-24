import pandas as pd
import os

input_file = 'arxiv-metadata-oai-snapshot.json'
output_file = 'filtered_arxiv.json'

target_categories = [
    'cs.AI', 'cs.LG', 'cs.CV', 'cs.CL', 
    'cs.NE', 'cs.RO', 'stat.ML', 'math.OC'
]
# 정규표현식 패턴 생성
pattern = '|'.join([cat.replace('.', r'\.') for cat in target_categories])

# 기존 출력 파일이 있다면 덮어쓰지 않고 초기화하기 위해 삭제
if os.path.exists(output_file):
    os.remove(output_file)

total_collected = 0

# chunksize=5000으로 메모리를 제어하며 끝까지 순회
for chunk in pd.read_json(input_file, lines=True, chunksize=5000):
    
    # 카테고리 필터링 및 결측치 제거
    filtered_chunk = chunk[chunk['categories'].str.contains(pattern, na=False)]
    filtered_chunk = filtered_chunk.dropna(subset=['title', 'abstract'])
    
    if not filtered_chunk.empty:
        # 필요한 컬럼(메타데이터)만 선택
        final_data = filtered_chunk[['id', 'title', 'abstract', 'categories', 'update_date']]
        
        # JSON Lines 형식으로 즉시 이어 쓰기 (mode='a')
        # force_ascii=False 옵션은 유니코드(특수문자 등)가 깨지지 않고 그대로 저장되게 합니다.
        final_data.to_json(output_file, orient='records', lines=True, force_ascii=False, mode='a')
        
        total_collected += len(final_data)
        print(f"누적 저장된 데이터: {total_collected} 개...")

print(f"\n전체 AI/ML 카테고리 논문 JSON 저장 완료! 총 {total_collected} 건")