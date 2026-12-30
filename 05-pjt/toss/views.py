import logging

from django.contrib import messages
from django.shortcuts import render, redirect

from .models import Toss
from .crawler import fetch_comments
from .preprocess import clean_comments, filter_inappropriate, CRITERIA, CommentFilterError
from .augment import augment_comments


logger = logging.getLogger(__name__)


def search(request):
    if request.method == 'POST':
        company_name = request.POST.get('company_name', '').strip()

        # 새 검색 실패 시 이전 결과가 표시되지 않도록 초기화
        request.session.pop('toss_result_id', None)

        if not company_name:
            messages.warning(request, '회사 이름을 입력해 주세요.')
            return redirect('toss:search')

        if len(company_name) > 50:
            messages.warning(request, '회사 이름은 50자 이내로 입력해 주세요.')
            return redirect('toss:search')

        try:
            # 1. 실제 종목명과 댓글 수집
            actual_company_name, comments_raw = fetch_comments(
                company_name,
                limit=20,
                headless=False,
            )

            if not actual_company_name:
                messages.warning(
                    request,
                    '종목 정보를 확인하지 못했습니다. '
                    '회사 이름을 확인하거나 잠시 후 다시 시도해 주세요.',
                )
                return redirect('toss:search')

            if len(actual_company_name) > 50:
                messages.warning(
                    request,
                    '조회된 종목명이 저장 가능한 길이를 초과했습니다.',
                )
                return redirect('toss:search')

            comments_raw = list(comments_raw)

            if not comments_raw:
                messages.info(
                    request,
                    f'{actual_company_name}의 댓글을 수집하지 못했습니다. '
                    '댓글이 없거나 페이지 로딩에 문제가 있을 수 있습니다.',
                )
                return redirect('toss:search')

            # 2. 댓글 정제
            cleaned_comments = clean_comments(comments_raw)

            # 3. 부적절한 댓글 제거
            if cleaned_comments:
                comments_filtered, removed_comments = filter_inappropriate(
                    cleaned_comments,
                    CRITERIA['basic'],
                )
            else:
                comments_filtered, removed_comments = [], []

            # 4. 전처리 댓글 기반 증강
            if comments_filtered:
                comments_augmented = augment_comments(comments_filtered)

                if not comments_augmented:
                    messages.warning(
                        request,
                        '사용 가능한 증강 결과를 얻지 못했습니다. '
                        '원본과 전처리 결과만 저장합니다.',
                    )
            else:
                comments_augmented = []

                messages.info(
                    request,
                    '전처리 기준을 통과한 댓글이 없어 '
                    '증강을 진행하지 않았습니다. 원본 댓글은 저장합니다.',
                )

            # 5. 실제 종목명으로 DB 저장
            toss = Toss.objects.create(
                company=actual_company_name,
                comments_raw=comments_raw,
                comments_filtered=comments_filtered,
                comments_augmented=comments_augmented,
            )

            request.session['toss_result_id'] = toss.pk

            print(f'[입력 검색어] {company_name}')
            print(f'[실제 종목명] {actual_company_name}')
            print(f'[수집 완료] {len(comments_raw)}개')
            print(f'[부적절 댓글 제거] {len(removed_comments)}개')
            print(f'[전처리 완료] {len(comments_filtered)}개')
            print(f'[증강 완료] {len(comments_augmented)}개')
            print(f'[DB 저장 완료] ID: {toss.pk}')

        except CommentFilterError:
            logger.exception('부적절 댓글 필터링 실패: %s', company_name)
            messages.error(
                request,
                '부적절한 댓글을 검사하지 못해 처리를 중단했습니다. '
                '증강 및 저장을 진행하지 않았습니다. 잠시 후 다시 시도해 주세요.',
            )

        except Exception:
            # 상세 오류는 서버 터미널에 기록
            logger.exception('댓글 수집 또는 처리 실패: %s', company_name)

            messages.error(
                request,
                '댓글 수집 또는 데이터 처리 중 오류가 발생했습니다. '
                '잠시 후 다시 시도해 주세요.',
            )

        # 새로고침 시 크롤링·LLM 호출·DB 저장 반복 방지
        return redirect('toss:search')

    # 6. 저장된 결과 조회
    result_id = request.session.get('toss_result_id')
    result = None

    try:
        toss = Toss.objects.filter(pk=result_id).first()

        if toss:
            # 원본·전처리·증강 목록 통합
            merged_comments = [
                {'text': text, 'source': 'raw'}
                for text in toss.comments_raw
            ]

            merged_comments.extend(
                {'text': text, 'source': 'preprocessed'}
                for text in toss.comments_filtered
            )

            merged_comments.extend(
                {
                    'text': text,
                    'source': 'augmented',
                    'origin_index': idx,
                }
                for idx, text in enumerate(toss.comments_augmented)
            )

            # 기존 base.html에서 사용하는 이름 유지
            result = {
                'company_name': toss.company,
                'original_comments': toss.comments_raw,
                'final_comments': toss.comments_filtered,
                'augmented_comments': toss.comments_augmented,
                'merged_comments': merged_comments,
                'removed_count': (
                    len(toss.comments_raw) - len(toss.comments_filtered)
                ),
            }

    except Exception:
        logger.exception('저장된 댓글 결과 조회 실패')

        messages.error(
            request,
            '저장된 결과를 불러오지 못했습니다. 잠시 후 다시 시도해 주세요.',
        )

    return render(request, 'base.html', {
        'result': result,
    })