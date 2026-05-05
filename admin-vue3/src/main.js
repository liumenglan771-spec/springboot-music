import { createApp } from 'vue'
import ElementPlus from 'element-plus'
import 'element-plus/dist/index.css'

import App from '@/App.vue'
import AdminActionButton from '@/components/common/AdminActionButton.vue'
import AdminListToolbar from '@/components/common/AdminListToolbar.vue'
import AdminSearchActions from '@/components/common/AdminSearchActions.vue'
import AdminSearchSelectField from '@/components/common/AdminSearchSelectField.vue'
import AdminSearchTextField from '@/components/common/AdminSearchTextField.vue'
import AdminTableActions from '@/components/common/AdminTableActions.vue'
import router from '@/router'
import BreadCrumbs from '@/components/common/BreadCrumbs.vue'
import Editor from '@/components/common/Editor.vue'
import ExcelFileUpload from '@/components/common/ExcelFileUpload.vue'
import FileUpload from '@/components/common/FileUpload.vue'
import SvgIcon from '@/components/SvgIcon/index.vue'
import '@/assets/css/style.scss'
import '@/icons'
import { consumeFrontLogoutFlag } from '@/utils/auth'

consumeFrontLogoutFlag()

const app = createApp(App)

app.component('admin-action-button', AdminActionButton)
app.component('admin-list-toolbar', AdminListToolbar)
app.component('admin-search-actions', AdminSearchActions)
app.component('admin-search-select-field', AdminSearchSelectField)
app.component('admin-search-text-field', AdminSearchTextField)
app.component('admin-table-actions', AdminTableActions)
app.component('bread-crumbs', BreadCrumbs)
app.component('editor', Editor)
app.component('excel-file-upload', ExcelFileUpload)
app.component('file-upload', FileUpload)
app.component('svg-icon', SvgIcon)

app.use(router)
app.use(ElementPlus)

app.mount('#app')
