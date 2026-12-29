export interface DataResponse {
  code: number
  message: string
}

export interface UploadResponseData extends DataResponse {
  data: UploadData
}

export interface UploadData {
  originalName: string
  diskName: string
  size: number
  url: string
}
