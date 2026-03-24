import pandas as pd
import os

def filter_arxiv_category_data(input_path, output_path, categories, start_date='2019-01-01', chunk_size=5000):
    """
    대용량 ArXiv 메타데이터에서 특정 카테고리와 날짜를 기준으로 필터링하여 저장하는 함수
    """
    # 기존 출력 파일 초기화
    if os.path.exists(output_path):
        os.remove(output_path)
        print(f"기존 파일({output_path})을 삭제하고 새로 시작합니다.")

    # 정규표현식 패턴 생성 (카테고리 매칭용)
    pattern = '|'.join([cat.replace('.', r'\.') for cat in categories])
    total_collected = 0
    total_dropped_by_null = 0

    print(f"필터링 시작 (기준 날짜: {start_date}, 카테고리: {len(categories)}종)")

    # Chunk 단위 순회 (메모리 제어)
    for chunk in pd.read_json(input_path, lines=True, chunksize=chunk_size):
        
        # 카테고리 필터링 및 결측치 제거
        filtered = chunk[chunk['categories'].str.contains(pattern, na=False)]
        
        before_dropna = len(filtered)
        filtered = filtered.dropna(subset=['title', 'abstract'])
        after_dropna = len(filtered)
        
        total_dropped_by_null += (before_dropna - after_dropna)
        
        # 날짜 필터링 (최신 데이터 위주)
        filtered['update_date'] = pd.to_datetime(filtered['update_date'], format='%Y-%m-%d', errors='coerce')
        filtered = filtered[filtered['update_date'] >= start_date]
        
        if not filtered.empty:
            # 필요한 컬럼만 선택
            final_data = filtered[['id', 'title', 'abstract', 'categories', 'update_date']]
            
            # JSON Lines 형식으로 즉시 이어 쓰기 (Append mode)
            final_data['update_date'] = final_data['update_date'].astype('int64') // 10**6
            final_data.to_json(output_path, orient='records', lines=True, force_ascii=False, mode='a')
            
            total_collected += len(final_data)
            if total_collected % 5000 == 0 or total_collected < 5000:
                print(f"현재까지 {total_collected}개 데이터 수집 완료...")

    print("\n필터링 완료!")
    print(f"- 최종 저장된 데이터: {total_collected}건")
    print(f"- 결측치(Title/Abstract)로 제거된 데이터: {total_dropped_by_null}건")
    print(f"\n[데이터프레임 확인]\n{final_data.head(1)}")
    return total_collected

if __name__ == "__main__":
    # 설정값 정의
    INPUT_FILE = 'arxiv-metadata-oai-snapshot.json'
    OUTPUT_FILE = 'filtered_arxiv.json'
    TARGET_CATEGORIES = [
        'cs.AI', 'cs.LG', 'cs.CV', 'cs.CL', 
        'cs.NE', 'cs.RO', 'stat.ML', 'math.OC'
    ]
    START_DATE = '2019-01-01'

    # 함수 실행
    count = filter_arxiv_category_data(
        input_path=INPUT_FILE,
        output_path=OUTPUT_FILE,
        categories=TARGET_CATEGORIES,
        start_date=START_DATE
    )