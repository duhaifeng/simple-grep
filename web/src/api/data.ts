import client from './client'

export interface FileInfo {
  path: string
  size_bytes: number
  message_count: number
  modified_at: string
}

export async function listFiles(): Promise<FileInfo[]> {
  const { data } = await client.get<{ files: FileInfo[] }>('/api/data/files')
  return data.files
}

export async function uploadFile(file: File): Promise<{ path: string; message_count: number }> {
  const form = new FormData()
  form.append('file', file)
  const { data } = await client.post('/api/data/upload', form, {
    headers: { 'Content-Type': 'multipart/form-data' },
  })
  return data
}

export async function previewFile(
  file: string,
  limit = 50,
  offset = 0,
): Promise<{ file: string; total: number; messages: Record<string, any>[] }> {
  const { data } = await client.get('/api/data/preview', { params: { file, limit, offset } })
  return data
}
