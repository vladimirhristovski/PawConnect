import { Component, inject, signal } from '@angular/core';
import { toSignal } from '@angular/core/rxjs-interop';
import { form, FormField } from '@angular/forms/signals';
import { ActivatedRoute, Router, RouterLink, RouterLinkActive } from '@angular/router';
import { ReplaySubject, EMPTY, combineLatest, map, tap, switchMap, catchError } from 'rxjs';
import { AdminService } from '../../../core/services/admin.service';
import { LookupService } from '../../../core/services/lookup.service';
import { Pagination } from '../../../shared/pagination/pagination';
import { BusinessStatusCode } from '../../../core/models/business';
import { apiErrorMessage } from '../../../core/api-error';

@Component({
  selector: 'app-admin-businesses',
  imports: [FormField, RouterLink, RouterLinkActive, Pagination],
  templateUrl: './admin-businesses.html',
  styleUrl: './admin-businesses.css',
})
export class AdminBusinesses {
  private adminService = inject(AdminService);
  protected lookup = inject(LookupService);
  private route = inject(ActivatedRoute);
  private router = inject(Router);

  filterModel = signal<{ status: BusinessStatusCode | '' }>({ status: '' });
  filterForm = form(this.filterModel);

  loading = signal(true);
  loadError = signal<string | null>(null);
  error = signal<string | null>(null);
  actionBusy = signal(false);
  reload$ = new ReplaySubject<void>(1);

  page = toSignal(
    combineLatest([this.reload$, this.route.queryParamMap]).pipe(
      map(([, params]) => ({
        status: (params.get('status') ?? '') as BusinessStatusCode | '',
        pageNum: Number(params.get('page') ?? 0),
      })),
      tap(({ status }) => {
        this.filterModel.set({ status });
        this.loading.set(true);
        this.loadError.set(null);
      }),
      switchMap(({ status, pageNum }) =>
        this.adminService.searchBusinesses(status || undefined, pageNum).pipe(
          tap(() => this.loading.set(false)),
          catchError((err) => {
            this.loadError.set(apiErrorMessage(err, 'Could not load businesses.'));
            this.loading.set(false);
            return EMPTY;
          }),
        ),
      ),
    ),
  );

  constructor() {
    this.lookup.loadBusinessStatuses();
    this.reload$.next();
  }

  onFilterChange(): void {
    this.router.navigate([], {
      relativeTo: this.route,
      queryParams: { status: this.filterModel().status || null, page: null },
      queryParamsHandling: 'merge',
    });
  }

  goToPage(pageNum: number): void {
    this.router.navigate([], {
      relativeTo: this.route,
      queryParams: { page: pageNum || null },
      queryParamsHandling: 'merge',
    });
  }

  setStatus(id: number, status: BusinessStatusCode): void {
    this.error.set(null);
    this.actionBusy.set(true);
    this.adminService.updateBusinessStatus(id, status).subscribe({
      next: () => {
        this.actionBusy.set(false);
        this.reload$.next();
      },
      error: (err) => {
        this.actionBusy.set(false);
        this.error.set(apiErrorMessage(err, 'Could not update business status.'));
      },
    });
  }
}
