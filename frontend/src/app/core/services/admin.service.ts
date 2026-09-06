import { Service, inject } from '@angular/core';
import { HttpClient, HttpParams } from '@angular/common/http';
import { environment } from '../../../environments/environment';
import { User } from '../models/user';
import { Listing, ListingStatusCode } from '../models/listing';
import { Application, ApplicationStatusCode } from '../models/application';
import { Business, BusinessStatusCode } from '../models/business';
import { Page } from '../models/page';
import { UserSearchParams, UpdateUserStatusRequest } from '../models/admin';

@Service()
export class AdminService {
  private http = inject(HttpClient);
  private baseUrl = `${environment.apiUrl}/admin`;

  searchUsers(params: UserSearchParams) {
    let httpParams = new HttpParams();
    for (const [key, value] of Object.entries(params)) {
      if (value !== undefined && value !== null && value !== ('' as unknown)) {
        httpParams = httpParams.set(key, String(value));
      }
    }
    return this.http.get<Page<User>>(`${this.baseUrl}/users`, { params: httpParams });
  }

  updateUserStatus(id: number, request: UpdateUserStatusRequest) {
    return this.http.patch<User>(`${this.baseUrl}/users/${id}/status`, request);
  }

  deleteUser(id: number) {
    return this.http.delete<void>(`${this.baseUrl}/users/${id}`);
  }

  searchListings(status: ListingStatusCode | undefined, page = 0, size = 20) {
    let params = new HttpParams().set('page', page).set('size', size);
    if (status) params = params.set('status', status);
    return this.http.get<Page<Listing>>(`${this.baseUrl}/listings`, { params });
  }

  searchApplications(status: ApplicationStatusCode | undefined, page = 0, size = 20) {
    let params = new HttpParams().set('page', page).set('size', size);
    if (status) params = params.set('status', status);
    return this.http.get<Page<Application>>(`${this.baseUrl}/applications`, { params });
  }

  searchBusinesses(status: BusinessStatusCode | undefined, page = 0, size = 20) {
    let params = new HttpParams().set('page', page).set('size', size);
    if (status) params = params.set('status', status);
    return this.http.get<Page<Business>>(`${this.baseUrl}/businesses`, { params });
  }

  updateBusinessStatus(id: number, status: BusinessStatusCode) {
    return this.http.patch<Business>(`${this.baseUrl}/businesses/${id}/status`, { status });
  }
}
