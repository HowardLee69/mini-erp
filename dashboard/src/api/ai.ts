import { post } from './client'
import type { NLQueryResult } from '../types/nlQuery'

export function askAi(question: string) {
  return post<NLQueryResult>('/nl-query', { question })
}
