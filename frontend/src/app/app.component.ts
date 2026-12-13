import { Component } from '@angular/core';
import { RouterOutlet } from '@angular/router';
import { ToastContainerComponent } from './shared/toast/toast-container.component';
import { LoaderComponent } from './shared/loader/loader.component';
import { ConfirmDialogComponent } from './shared/confirm/confirm-dialog.component';

@Component({
  selector: 'app-root',
  standalone: true,
  imports: [RouterOutlet, ToastContainerComponent, LoaderComponent, ConfirmDialogComponent],
  template: `
    <router-outlet/>
    <app-loader/>
    <app-confirm-dialog/>
    <app-toast-container/>
  `
})
export class AppComponent {}
