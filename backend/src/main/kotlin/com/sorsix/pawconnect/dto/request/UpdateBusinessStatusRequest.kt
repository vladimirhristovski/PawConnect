package com.sorsix.pawconnect.dto.request

import jakarta.validation.constraints.NotBlank
import jakarta.validation.constraints.Size

data class UpdateBusinessStatusRequest(
    @field:NotBlank @field:Size(max = 40) val status: String,
)
