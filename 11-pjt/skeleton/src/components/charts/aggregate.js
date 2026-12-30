// 여러 차트가 함께 쓰는 집계 함수

// 1. 항목을 key 필드 값별로 묶기
//    groupBy(items, 'province') → { '서울': [항목, 항목, ...], '경기': [...], ... }
export function groupBy(items, key) {
  const groups = {}
  for (const item of items) {
    const value = item[key]
    // TODO 1: groups[value]가 없으면 빈 배열로 만들고, item을 push
    if (groups[value] === undefined) {
        groups[value] = []
    }
    groups[value].push(item)

  }
  return groups
}

// 2. 숫자 배열의 평균
export function mean(values) {
  if (values.length === 0) return 0
  // TODO 2: 합계 / 개수
  const sum = values.reduce((acc, v) => acc + v, 0)
  return sum / values.length
}

// 3. 숫자 배열의 중앙값
export function median(values) {
  if (values.length === 0) return 0
  const sorted = [...values].sort((a, b) => a - b)
  const mid = Math.floor(sorted.length / 2)
  // TODO 3: 개수가 홀수면 sorted[mid],
  //         짝수면 가운데 두 값(sorted[mid - 1], sorted[mid])의 평균
  if (sorted.length % 2 === 1) {
    return sorted[mid]
  }
  return (sorted[mid-1]+sorted[mid])/2
}

