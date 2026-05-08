import axios from 'axios';
import type { AxiosError, AxiosInstance, AxiosRequestConfig, AxiosResponse, InternalAxiosRequestConfig } from 'axios';
import { IResponse } from './type';
import { ADMIN_USER_TOKEN, BASE_URL, USER_TOKEN } from '/@/store/constants';

const service: AxiosInstance = axios.create({
  baseURL: BASE_URL + '',
  timeout: 15000,
});

service.interceptors.request.use(
  (config: InternalAxiosRequestConfig) => {
    const adminToken = localStorage.getItem(ADMIN_USER_TOKEN);
    const userToken = localStorage.getItem(USER_TOKEN);

    if (adminToken) {
      config.headers.ADMINTOKEN = adminToken;
    }
    if (userToken) {
      config.headers.TOKEN = userToken;
    }

    return config;
  },
  (error: AxiosError) => {
    return Promise.reject(error);
  },
);

service.interceptors.response.use(
  (response: AxiosResponse) => {
    if (response.status === 200) {
      if (response.data.code === 0 || response.data.code === 200) {
        return response;
      }
      return Promise.reject(response.data);
    }
    return Promise.reject(response.data);
  },
  (error: any) => {
    const status = error?.response?.status;
    if (status === 404) {
      // todo
    } else if (status === 403) {
      // todo
    }
    return Promise.reject(error);
  },
);

const request = <T = any>(config: AxiosRequestConfig): Promise<T> => {
  const conf = config;
  return new Promise((resolve, reject) => {
    service
      .request<any, AxiosResponse<IResponse>>(conf)
      .then((res: AxiosResponse<IResponse>) => {
        const data = res.data;
        resolve(data as T);
      })
      .catch((err) => {
        reject(err);
      });
  });
};

export function get<T = any>(config: AxiosRequestConfig): Promise<T> {
  return request({ ...config, method: 'GET' });
}

export function post<T = any>(config: AxiosRequestConfig): Promise<T> {
  return request({ ...config, method: 'POST' });
}

export default request;

export type { AxiosInstance, AxiosResponse };
