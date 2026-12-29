import request from '@/utils/request'
import type { UploadResponseData, UploadData } from './type'
const API = {
  //上传图片的地址
  UPLOADFILE_URL: '/api/files/upload'
} as const

//后端下划线命名方式转换成驼峰式
const formUploadResponse = (data: any): UploadData => {
  return {
    originalName: data.original_name,
    diskName: data.disk_name,
    size: data.size,
    url: data.url
  }
}

//上传图片的接口
//用FormData把文件以multpart/form-data格式发送给后端上传的接口
export const reqUploadFile = async (file: File) => {
  const formData = new FormData()
  //这里的file是字段名，需要和后端接口中的字段名称保持一致
  formData.append('file', file)
  //注意：这里后端返回的数据，UploadResponseData中的属性名称是下划线形式
  let result = await request.post<any, any>(API.UPLOADFILE_URL, formData)
  //这里不捕获异常，异常会向上抛，调用方用try/catch处理异常
  if (result.code == 200) {
    //将后端的下划线式转换成驼峰式
    result.data = formUploadResponse(result.data)
    return result
  }
}
