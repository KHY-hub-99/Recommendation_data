import pandas as pd
import re

def clean_text(text):
    """
    텍스트 내 불필요한 공백 및 줄바꿈을 제거하는 유틸리티 함수
    """
    if not isinstance(text, str):
        return ""
    # 줄바꿈을 띄어쓰기로 치환
    text = text.replace('\n', ' ')
    # 2개 이상의 연속된 공백을 1개로 압축 (정규표현식 사용)
    text = re.sub(r'\s+', ' ', text)
    return text.strip()

def preprocess_arxiv_data(input_path, output_path):
    """
    ArXiv 데이터를 로드하여 정렬, 중복 제거 및 텍스트 정제를 수행하는 메인 함수
    """
    print(f"데이터 로딩 중: {input_path}")
    df = pd.read_json(input_path, lines=True)
    
    # 정렬 및 중복 제거 (논리적 근거 확인 필요 - 아래 섹션 참조)
    # 최신 데이터를 유지하기 위해 보통 내림차순(False) 정렬 후 첫 번째 값을 남깁니다.
    sort_df = df.sort_values(by='update_date', ascending=False)
    sort_df = sort_df.drop_duplicates(subset=['id'], keep='first')
    
    print(f"중복 제거 후 남은 데이터 건수: {len(sort_df)}개")

    # 2. 텍스트 정제 (Vectorization 전처리)
    print("텍스트 정제 및 page_content 생성 중...")
    sort_df['title'] = sort_df['title'].apply(clean_text)
    sort_df['abstract'] = sort_df['abstract'].apply(clean_text)

    # 3. 모델 입력을 위한 통합 컬럼 생성
    sort_df['page_content'] = "Title: " + sort_df['title'] + ". Abstract: " + sort_df['abstract']

    # 4. 최종 파일 저장
    final_columns = ['id', 'page_content', 'update_date', 'categories']
    sort_df[final_columns].to_json(output_path, orient='records', lines=True, force_ascii=False)
    
    print(f"최종 정제 완료! 저장 경로: {output_path}")
    return sort_df[final_columns]

if __name__ == "__main__":
    INPUT_FILE = "filtered_arxiv.json"
    OUTPUT_FILE = "arxiv_final.json"
    
    sample_view = preprocess_arxiv_data(INPUT_FILE, OUTPUT_FILE)
    print(f"\n정제된 데이터 shpoe 확인 : {sample_view.shape}")
    print(sample_view.head(3))s